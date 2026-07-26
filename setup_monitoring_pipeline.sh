#!/bin/bash

# Quick setup script for DevOps AI Coach monitoring pipeline
cd ~/devops-ai-coach-mac
source central-server/venv/bin/activate

echo "🚀 Setting up monitoring data pipeline..."
echo ""

# 1. Create sample devices
echo "1️⃣  Creating sample devices..."
docker exec devops_postgres psql -U devops_user -d devops_ai_coach << 'SQL'
INSERT INTO devices (device_name, hostname, ip_address, device_type, status, last_seen)
VALUES
  ('web-server-01', 'web1.example.com', '192.168.1.10', 'server', 'active', NOW()),
  ('web-server-02', 'web2.example.com', '192.168.1.11', 'server', 'active', NOW()),
  ('db-server-01', 'db1.example.com', '192.168.1.20', 'server', 'active', NOW()),
  ('cache-01', 'redis1.example.com', '192.168.1.30', 'cache', 'active', NOW()),
  ('load-balancer-01', 'lb1.example.com', '192.168.1.5', 'loadbalancer', 'active', NOW())
ON CONFLICT (device_name) DO NOTHING;
SELECT COUNT(*) as devices_created FROM devices;
SQL

# 2. Create alerting rules
echo ""
echo "2️⃣  Creating alerting rules..."
docker exec devops_postgres psql -U devops_user -d devops_ai_coach << 'SQL'
INSERT INTO alerting_rules (rule_name, metric_type, condition, threshold, severity, enabled)
VALUES
  ('High CPU Usage', 'cpu', '>', 80, 'critical', true),
  ('Medium CPU Usage', 'cpu', '>', 70, 'high', true),
  ('High Memory Usage', 'memory', '>', 85, 'high', true),
  ('Critical Memory Usage', 'memory', '>', 95, 'critical', true),
  ('High Disk Usage', 'disk', '>', 90, 'high', true),
  ('High Network Latency', 'latency', '>', 150, 'high', true),
  ('High Error Rate', 'error_rate', '>', 5, 'medium', true)
ON CONFLICT (rule_name) DO NOTHING;
SELECT COUNT(*) as rules_created FROM alerting_rules;
SQL

# 3. Generate metrics and alerts
echo ""
echo "3️⃣  Generating metrics and alerts..."
python3 << 'PYTHON'
import psycopg2
import random
import datetime
from psycopg2.extras import execute_values

conn = psycopg2.connect(
    host="127.0.0.1",
    database="devops_ai_coach",
    user="devops_user",
    password="change_me_secure_password"
)
cursor = conn.cursor()

# Get devices
cursor.execute("SELECT device_id, device_name FROM devices WHERE status = 'active'")
devices = cursor.fetchall()
print(f"✅ Found {len(devices)} devices")

# Generate metrics
metrics_data = []
now = datetime.datetime.now()

for device_id, device_name in devices:
    metrics_data.extend([
        (device_id, device_name, 'cpu', random.uniform(60, 95), now - datetime.timedelta(minutes=random.randint(0, 5))),
        (device_id, device_name, 'memory', random.uniform(50, 90), now - datetime.timedelta(minutes=random.randint(0, 5))),
        (device_id, device_name, 'disk', random.uniform(40, 85), now - datetime.timedelta(minutes=random.randint(0, 5))),
        (device_id, device_name, 'latency', random.uniform(20, 200), now - datetime.timedelta(minutes=random.randint(0, 5))),
        (device_id, device_name, 'error_rate', random.uniform(0, 10), now - datetime.timedelta(minutes=random.randint(0, 5)))
    ])

execute_values(cursor, """
    INSERT INTO metrics (device_id, source, metric_type, value, collected_at)
    VALUES %s
""", metrics_data, page_size=100)
conn.commit()
print(f"✅ Inserted {len(metrics_data)} metrics")

# Generate alerts
cursor.execute("SELECT rule_id, metric_type, condition, threshold, severity FROM alerting_rules WHERE enabled = true")
rules = cursor.fetchall()

alerts_data = []
for rule_id, metric_type, condition, threshold, severity in rules:
    cursor.execute("SELECT device_id, value FROM metrics WHERE metric_type = %s ORDER BY collected_at DESC LIMIT 5", (metric_type,))
    for device_id, value in cursor.fetchall():
        if (condition == '>' and value > threshold) or (condition == '<' and value < threshold):
            cursor.execute("SELECT device_name FROM devices WHERE device_id = %s", (device_id,))
            device_name = cursor.fetchone()[0]
            alerts_data.append((
                rule_id, device_name, metric_type, severity,
                f"{metric_type.replace('_', ' ').title()} Alert",
                f"{metric_type.replace('_', ' ').title()} is {value:.1f} (threshold: {threshold})",
                f'{{"value": {value:.1f}, "threshold": {threshold}}}',
                'active', now - datetime.timedelta(minutes=random.randint(1, 30))
            ))

if alerts_data:
    execute_values(cursor, """
        INSERT INTO alerts (rule_id, source, metric_type, severity, title, message, context, status, detected_at)
        VALUES %s
    """, alerts_data, page_size=100)
    conn.commit()
    print(f"✅ Generated {len(alerts_data)} alerts")
else:
    print("ℹ️  No alerts triggered")

cursor.close()
conn.close()
PYTHON

echo ""
echo "4️⃣  Verifying data..."
docker exec devops_postgres psql -U devops_user -d devops_ai_coach << 'SQL'
SELECT 'Devices' as resource, COUNT(*) as count FROM devices
UNION ALL SELECT 'Metrics', COUNT(*) FROM metrics
UNION ALL SELECT 'Alerts', COUNT(*) FROM alerts
UNION ALL SELECT 'Rules', COUNT(*) FROM alerting_rules;
SQL

echo ""
echo "✅ MONITORING PIPELINE READY!"
echo "🌐 Open: http://localhost:8501/5_Alerts"
