
const express = require('express');
const router = express.Router();
const { Order } = require('../models');

router.put('/orders/:id/status', async (req, res) => {
    try {
        const orderId = parseInt(req.params.id);
        const { status } = req.body;
        const allowedTransitions = {
            'pending': ['processing', 'shipped'],
            'processing': ['shipped', 'cancelled'],
            'shipped': ['delivered', 'cancelled'],
            'delivered': [],
            'cancelled': []
        };
        
        const order = await Order.findByPk(orderId);
        
        if (!order) {
            return res.status(404).json({ error: 'Order not found' });
        }
        
        // Attacker can send status='pending' after order is shipped
        // Should verify: if (!allowedTransitions[order.status]?.includes(status))...
        
        order.status = status;
        await order.save();
        
        res.json({ message: 'Status updated', order });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

module.exports = router;
