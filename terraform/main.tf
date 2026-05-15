provider "aws" {
  region = var.aws_region
}

module "networking" {
  source      = "./modules/networking"
  app_name    = var.app_name
  environment = var.environment
}

module "storage" {
  source      = "./modules/storage"
  app_name    = var.app_name
  environment = var.environment
}

module "secrets" {
  source               = "./modules/secrets"
  app_name             = var.app_name
  anthropic_api_key    = var.anthropic_api_key
  bluesky_handle       = var.bluesky_handle
  bluesky_app_password = var.bluesky_app_password
  app_password         = var.app_password
}

module "compute" {
  source              = "./modules/compute"
  app_name            = var.app_name
  environment         = var.environment
  aws_region          = var.aws_region
  subnet_id           = module.networking.subnet_id
  security_group_id   = module.networking.security_group_id
  s3_logs_bucket_arn  = module.storage.bucket_arn
  ssm_parameter_arns  = values(module.secrets.parameter_arns)
}
