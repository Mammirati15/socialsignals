resource "aws_ssm_parameter" "anthropic_api_key" {
  name  = "/${var.app_name}/anthropic_api_key"
  type  = "SecureString"
  value = var.anthropic_api_key

  tags = { App = var.app_name }
}

resource "aws_ssm_parameter" "bluesky_handle" {
  name  = "/${var.app_name}/bluesky_handle"
  type  = "String"
  value = var.bluesky_handle

  tags = { App = var.app_name }
}

resource "aws_ssm_parameter" "bluesky_app_password" {
  name  = "/${var.app_name}/bluesky_app_password"
  type  = "SecureString"
  value = var.bluesky_app_password

  tags = { App = var.app_name }
}

resource "aws_ssm_parameter" "app_password" {
  name  = "/${var.app_name}/app_password"
  type  = "SecureString"
  value = var.app_password

  tags = { App = var.app_name }
}
