variable "app_name" {
  type = string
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
