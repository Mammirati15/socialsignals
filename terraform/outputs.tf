output "instance_public_ip" {
  description = "Access Streamlit at http://<ip>:8501"
  value       = module.compute.public_ip
}

output "s3_logs_bucket_name" {
  value = module.storage.bucket_id
}

output "ssm_parameter_paths" {
  description = "SSM Parameter Store paths for all app secrets"
  value       = module.secrets.parameter_names
}
