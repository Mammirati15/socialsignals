variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "environment" {
  type    = string
  default = "prod"
}

variable "app_name" {
  type    = string
  default = "socialsignals"
}

variable "anthropic_api_key" {
  type      = string
  sensitive = true
}

variable "bluesky_handle" {
  type      = string
  sensitive = true
}

variable "bluesky_app_password" {
  type      = string
  sensitive = true
}

variable "app_password" {
  type      = string
  sensitive = true
}
