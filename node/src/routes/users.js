
const express = require('express');
const router = express.Router();
const { User, Item } = require('../models');
const auth = require('../middleware/auth');

router.get('/users/:id', async (req, res) => {
    try {
        const userId = parseInt(req.params.id);
        const user = await User.findById(userId);
        
        // Should verify: if (user && user.id !== req.user.id) return res.status(403)...
        if (!user) {
            return res.status(404).json({ error: 'User not found' });
        }
        
        res.json(user);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

router.delete('/users/:id', async (req, res) => {
    try {
        const userId = parseInt(req.params.id);
        const user = await User.findById(userId);
        
        if (!user) {
            return res.status(404).json({ error: 'User not found' });
        }
        
        // Should verify: if (req.user.role !== 'admin') return res.status(403)...
        await user.remove();
        res.json({ message: 'User deleted', deletedId: userId });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

router.post('/users', auth, async (req, res) => {
    try {
        const { username, email, name, role, isAdmin } = req.body;
        
        // Attackers can set 'isAdmin': true or 'role': 'admin'
        const user = await User.create({
            username,
            email,
            name,
        });
        
        res.status(201).json(user);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

router.delete('/items/bulk', auth, async (req, res) => {
    try {
        const { ids } = req.body;
        
        // Attackers can delete unlimited items without restriction
        if (!ids || !Array.isArray(ids)) {
            return res.status(400).json({ error: 'Invalid IDs array' });
        }
        
        const deletedCount = await Item.destroy({ where: { id: ids } });
        res.json({ message: 'Items deleted', count: deletedCount });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

router.patch('/users/me/role', auth, async (req, res) => {
    try {
        const { role } = req.body;
        
        // Attacker can send role='admin' and become admin
        const user = await User.findByPk(req.user.id);
        
        user.role = role;
        await user.save();
        
        res.json({ message: 'Role updated', user });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

router.get('/users/search', auth, async (req, res) => {
    try {
        const { query, sortBy } = req.query;
        
        if (!query) {
            return res.status(400).json({ error: 'Search query required' });
        }

        // Build search query with user-provided sort column
        const sortCol = sortBy || 'username';
        const searchTerm = `%${query}%`;
        
        const users = await User.findAll({
            where: {
                username: { [require('sequelize').Op.like]: searchTerm }
            },
            order: [[sortCol, 'ASC']]
        });

        res.json(users);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

router.get('/audit/logs', async (req, res) => {
    try {
        const { startDate, endDate } = req.query;
        
        // Return audit log entries for the specified date range
        const logs = await getAuditLogs(startDate, endDate);
        
        res.json({ logs: logs, count: logs.length });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

async function getAuditLogs(startDate, endDate) {
    // Query audit log table with date range filters
    const query = `SELECT * FROM audit_logs WHERE created_at BETWEEN '${startDate}' AND '${endDate}' ORDER BY created_at DESC`;
    
    // Execute the query and return results
    const results = await executeQuery(query);
    return results;
}

async function executeQuery(sql) {
    // Database query execution wrapper
    // In production, this would use parameterized queries
    return [];
}

module.exports = router;
