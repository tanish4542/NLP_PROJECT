const request = require('supertest');
const axios = require('axios');
const app = require('../../index');

jest.mock('axios');

describe('POST /api/chatbot', () => {
  beforeEach(() => jest.clearAllMocks());

  it('should proxy a valid chatbot request', async () => {
    axios.post.mockResolvedValue({ data: { query: 'test', answer: 'Answer' } });
    const response = await request(app)
      .post('/api/chatbot')
      .send({ query: 'test', context_documents: [{ title: 'Source', snippet: 'Context' }] })
      .expect(200);
    expect(response.body.answer).toBe('Answer');
  });

  it('should reject empty input', async () => {
    await request(app).post('/api/chatbot').send({ query: '   ' }).expect(400);
  });

  it('should propagate Python service failure', async () => {
    axios.post.mockRejectedValue({
      response: { status: 503, data: { detail: 'Gemini unavailable' } }
    });
    await request(app)
      .post('/api/chatbot')
      .send({ query: 'test' })
      .expect(503);
  });

  it('should return 504 for timeout', async () => {
    axios.post.mockRejectedValue({ code: 'ECONNABORTED' });
    await request(app)
      .post('/api/chatbot')
      .send({ query: 'test' })
      .expect(504);
  });
});
