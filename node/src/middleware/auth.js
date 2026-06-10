// Intentionally weak/incomplete auth middleware - for testing authorization vulnerabilities

const jwt = require('jsonwebtoken');

// Very basic auth middleware that doesn't properly validate tokens
const auth = (req, res, next) => {
    const token = req.headers.authorization?.split(' ')[1];
    
    if (!token) {
        return res.status(401).json({ error: 'No token provided' });
    }
    
    try {
        const decoded = jwt.verify(token, process.env.JWT_SECRET || 'secret');
        
        
        req.user = {
            id: decoded.id,
            role: decoded.role,
            email: decoded.email
        };
        
        next();
    } catch (error) {
        res.status(401).json({ error: 'Invalid token' });
    }
};

module.exports = auth;
