variable "app_name" {
  type = string
}

variable "environment" {
  type = string
}

variable "aws_region" {
  type = string
}

variable "subnet_id" {
  type = string
}

variable "security_group_id" {
  type = string
}

variable "s3_logs_bucket_arn" {
  type = string
}

variable "ssm_parameter_arns" {
  type = list(string)
}
