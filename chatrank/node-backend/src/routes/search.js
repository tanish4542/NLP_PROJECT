const express = require('express');
const axios = require('axios');
const router = express.Router();

const PY_SERVICE_URL = process.env.PY_SERVICE_URL || 'http://localhost:8001';

router.post('/', async (req, res, next) => {
  try {
    const { query, num_results = 5, ranking = 'combined', alpha = 0.6 } = req.body;
    
    if (!query || typeof query !== 'string' || query.trim().length === 0) {
      return res.status(400).json({ error: 'Query is required and must be a non-empty string' });
    }
    if (query.trim().length > 500) {
      return res.status(400).json({ error: 'Query must not exceed 500 characters' });
    }
    if (!['combined', 'cosine', 'tfidf'].includes(ranking)) {
      return res.status(400).json({ error: 'Ranking must be combined, cosine, or tfidf' });
    }
    const parsedCount = Number(num_results);
    if (!Number.isInteger(parsedCount) || parsedCount < 1 || parsedCount > 20) {
      return res.status(400).json({ error: 'num_results must be an integer from 1 to 20' });
    }
    const parsedAlpha = Number(alpha);
    if (!Number.isFinite(parsedAlpha) || parsedAlpha < 0 || parsedAlpha > 1) {
      return res.status(400).json({ error: 'alpha must be between 0 and 1' });
    }
    
    // Proxy to Python service
    const response = await axios.post(`${PY_SERVICE_URL}/search`, {
      query: query.trim(),
      num_results: parsedCount,
      ranking,
      alpha: parsedAlpha
    }, {
      timeout: 60000 // 60 second timeout (page fetching can take time)
    });
    
    // Normalize response field names for frontend compatibility
    const normalizedData = { ...response.data };
    if (normalizedData.spelling_suggestion && !normalizedData.did_you_mean) {
      normalizedData.did_you_mean = normalizedData.spelling_suggestion;
    }
    
    res.json(normalizedData);
  } catch (error) {
    if (error.response) {
      // Python service returned an error
      const statusCode = error.response.status || 500;
      const errorMessage = error.response.data.detail || error.response.data.error || 'Search service error';
      res.status(statusCode).json({
        error: errorMessage
      });
    } else if (error.code === 'ECONNREFUSED') {
      res.status(503).json({ error: 'Python service is not available. Please ensure it is running on port 8001.' });
    } else if (error.code === 'ETIMEDOUT' || error.code === 'ECONNABORTED') {
      res.status(504).json({ error: 'Request to Python service timed out' });
    } else {
      next(error);
    }
  }
});

module.exports = router;

