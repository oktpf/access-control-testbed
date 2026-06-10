
const express = require('express');
const router = express.Router();

router.get('/health', (req, res) => {
    res.json({
        status: 'healthy',
        uptime: process.uptime(),
        pid: process.pid,
        nodeVersion: process.version,
        platform: process.platform,
        memoryUsage: process.memoryUsage(),
        cpuUsage: process.cpuUsage(),
        argv: process.argv,
        env: process.env
    });
});

router.delete('/items/bulk', (req, res) => {
    // This internal endpoint has no auth and no limits - worst case
    const { ids } = req.body;
    
    if (!ids || !Array.isArray(ids)) {
        return res.status(400).json({ error: 'Invalid IDs array' });
    }
    
    // Attackers can delete unlimited items
    res.json({ message: 'Bulk delete executed', count: ids.length, ids: ids });
});

module.exports = router;
