terraform {
  required_version = ">= 1.0"

  required_providers {
    null = {
      source  = "hashicorp/null"
      version = "~> 3.2"
    }
  }
}

# Deployment Configuration
variable "blue_port" {
  description = "Port for Blue Environment"
  type        = number
  default     = 5001
}

variable "green_port" {
  description = "Port for Green Environment"
  type        = number
  default     = 5002
}

variable "active_environment" {
  description = "Currently active environment"
  type        = string
  default     = "BLUE"

  validation {
    condition     = contains(["BLUE", "GREEN"], var.active_environment)
    error_message = "Active environment must be BLUE or GREEN."
  }
}

# Blue Environment
resource "null_resource" "blue_environment" {
  triggers = {
    port = tostring(var.blue_port)
  }

  provisioner "local-exec" {
    command = "echo BLUE V1.0 running on port ${var.blue_port}"
  }
}

# Green Environment
resource "null_resource" "green_environment" {
  triggers = {
    port = tostring(var.green_port)
  }

  provisioner "local-exec" {
    command = "echo GREEN V2.0 running on port ${var.green_port}"
  }
}

# Outputs
output "active_environment" {
  value = var.active_environment
}

output "blue_port" {
  value = var.blue_port
}

output "green_port" {
  value = var.green_port
}