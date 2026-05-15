output "parameter_arns" {
  value = {
    anthropic_api_key    = aws_ssm_parameter.anthropic_api_key.arn
    bluesky_handle       = aws_ssm_parameter.bluesky_handle.arn
    bluesky_app_password = aws_ssm_parameter.bluesky_app_password.arn
    app_password         = aws_ssm_parameter.app_password.arn
  }
}

output "parameter_names" {
  value = {
    anthropic_api_key    = aws_ssm_parameter.anthropic_api_key.name
    bluesky_handle       = aws_ssm_parameter.bluesky_handle.name
    bluesky_app_password = aws_ssm_parameter.bluesky_app_password.name
    app_password         = aws_ssm_parameter.app_password.name
  }
}
