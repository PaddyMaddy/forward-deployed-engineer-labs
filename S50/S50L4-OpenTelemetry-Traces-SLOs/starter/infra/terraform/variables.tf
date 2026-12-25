variable "region" {
  type    = string
  default = "us-east-1"
}

variable "name" {
  type    = string
  default = "support"
}

variable "image" {
  description = "Container image (ECR URI with tag); the pipeline passes the commit SHA tag"
  type        = string
}

variable "desired_count" {
  type    = number
  default = 2
}

variable "canary_percent" {
  type    = number
  default = 10
}
