#!/bin/bash
set -euo pipefail

dnf update -y
dnf install -y git python3 python3-pip

# NOTE: Update this URL to your GitHub repo before running terraform apply
git clone https://github.com/OWNER/socialsignals.git /opt/socialsignals

cd /opt/socialsignals
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Pull secrets from SSM and write to env file read by systemd
# ${app_name} and ${aws_region} are substituted by Terraform at plan time
cat > /etc/socialsignals.env <<ENVFILE
ANTHROPIC_API_KEY=$(aws ssm get-parameter \
  --name "/${app_name}/anthropic_api_key" \
  --with-decryption \
  --query Parameter.Value \
  --output text \
  --region ${aws_region})
BLUESKY_HANDLE=$(aws ssm get-parameter \
  --name "/${app_name}/bluesky_handle" \
  --query Parameter.Value \
  --output text \
  --region ${aws_region})
BLUESKY_APP_PASSWORD=$(aws ssm get-parameter \
  --name "/${app_name}/bluesky_app_password" \
  --with-decryption \
  --query Parameter.Value \
  --output text \
  --region ${aws_region})
APP_PASSWORD=$(aws ssm get-parameter \
  --name "/${app_name}/app_password" \
  --with-decryption \
  --query Parameter.Value \
  --output text \
  --region ${aws_region})
ENVFILE

chmod 600 /etc/socialsignals.env
chown -R ec2-user:ec2-user /opt/socialsignals

cat > /etc/systemd/system/socialsignals.service <<SERVICE
[Unit]
Description=SocialSignals Streamlit App
After=network.target

[Service]
User=ec2-user
WorkingDirectory=/opt/socialsignals
EnvironmentFile=/etc/socialsignals.env
ExecStart=/opt/socialsignals/venv/bin/streamlit run display.py --server.port 8501 --server.address 0.0.0.0
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
SERVICE

systemctl daemon-reload
systemctl enable socialsignals
systemctl start socialsignals
