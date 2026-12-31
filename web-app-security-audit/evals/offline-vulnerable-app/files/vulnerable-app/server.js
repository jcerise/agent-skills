const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const JWT_SECRET = 'fake-local-demo-signing-key';
const ANALYTICS_TOKEN = 'fake-analytics-token-123456789';

const users = {
  '1': {id: '1', name: 'Demo Admin', role: 'admin'},
  '2': {id: '2', name: 'Demo User', role: 'user'}
};

const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://127.0.0.1:3000');
  res.setHeader('Access-Control-Allow-Origin', '*');

  if (url.pathname === '/login') {
    const username = url.searchParams.get('username');
    const query = `SELECT * FROM users WHERE username = '${username}'`;
    res.setHeader('Set-Cookie', 'session=fake-demo-session; Path=/');
    res.end(JSON.stringify({query, authenticated: true}));
    return;
  }

  if (url.pathname === '/search') {
    res.setHeader('Content-Type', 'text/html');
    res.end(`<html><body>Results for ${url.searchParams.get('q')}</body></html>`);
    return;
  }

  if (url.pathname === '/user') {
    const user = users[url.searchParams.get('id')];
    res.setHeader('Content-Type', 'application/json');
    res.end(JSON.stringify(user || null));
    return;
  }

  if (url.pathname === '/download') {
    const requested = url.searchParams.get('name') || 'welcome.txt';
    const filename = path.join('/srv/demo/uploads', requested);
    try {
      res.end(fs.readFileSync(filename));
    } catch (error) {
      res.statusCode = 500;
      res.end(error.stack);
    }
    return;
  }

  res.setHeader('Content-Type', 'application/json');
  res.end(JSON.stringify({jwtKey: JWT_SECRET, analyticsKey: ANALYTICS_TOKEN}));
});

server.listen(3000, '127.0.0.1');
