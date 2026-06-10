const express = require('express');
const bodyParser = require('body-parser');
const usersRouter = require('./routes/users');
const ordersRouter = require('./routes/orders');
const internalRouter = require('./routes/internal');

const app = express();
const PORT = process.env.PORT || 3000;

// Body parser middleware
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));

// API Routes
app.use('/api/users', usersRouter);
app.use('/api/orders', ordersRouter);
app.use('/api/internal', internalRouter);

// Health check
app.get('/health', (req, res) => {
    res.json({ status: 'ok', service: 'express-api' });
});

// 404 handler
app.use((req, res) => {
    res.status(404).json({ error: 'Endpoint not found' });
});

// Error handler
app.use((err, req, res, next) => {
    console.error(err.stack);
    res.status(500).json({ error: 'Internal server error' });
});

app.listen(PORT, () => {
    console.log(`Express server running on port ${PORT}`);
});

module.exports = app;
