-- Basic Alert Rules for Production Monitoring (Corrected)

-- Clear existing rules (if any)
TRUNCATE TABLE alert_rules RESTART IDENTITY CASCADE;

-- CPU Alert Rules
INSERT INTO alert_rules (name, description, metric_type, condition, threshold, severity, enabled)
VALUES 
('CPU Critical', 'CPU usage exceeds 90% - critical', 'cpu', '>=', 90.0, 'critical', TRUE),
('CPU High', 'CPU usage exceeds 80% - high priority', 'cpu', '>=', 80.0, 'high', TRUE),
('CPU Warning', 'CPU usage exceeds 70% - warning', 'cpu', '>=', 70.0, 'warning', TRUE);

-- Memory Alert Rules
INSERT INTO alert_rules (name, description, metric_type, condition, threshold, severity, enabled)
VALUES 
('Memory Critical', 'Memory usage exceeds 90% - critical', 'memory', '>=', 90.0, 'critical', TRUE),
('Memory High', 'Memory usage exceeds 85% - high priority', 'memory', '>=', 85.0, 'high', TRUE),
('Memory Warning', 'Memory usage exceeds 75% - warning', 'memory', '>=', 75.0, 'warning', TRUE);

-- Disk Alert Rules
INSERT INTO alert_rules (name, description, metric_type, condition, threshold, severity, enabled)
VALUES 
('Disk Critical', 'Disk usage exceeds 95% - critical', 'disk', '>=', 95.0, 'critical', TRUE),
('Disk High', 'Disk usage exceeds 90% - high priority', 'disk', '>=', 90.0, 'high', TRUE),
('Disk Warning', 'Disk usage exceeds 80% - warning', 'disk', '>=', 80.0, 'warning', TRUE);
