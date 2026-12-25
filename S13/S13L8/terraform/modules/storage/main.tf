variable "environment" {
  type = string
}

variable "name" {
  description = "Bucket name suffix, e.g. assistant-data"
  type        = string
}

variable "versioning" {
  type    = bool
  default = false
}

variable "expire_days" {
  type    = number
  default = 30
}

resource "aws_s3_bucket" "this" {
  bucket        = "paddymaddy-${var.environment}-${var.name}"
  force_destroy = var.environment != "prod"
}

resource "aws_s3_bucket_public_access_block" "this" {
  bucket                  = aws_s3_bucket.this.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "this" {
  bucket = aws_s3_bucket.this.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "aws:kms"
    }
    bucket_key_enabled = true
  }
}

resource "aws_s3_bucket_versioning" "this" {
  bucket = aws_s3_bucket.this.id
  versioning_configuration {
    status = var.versioning ? "Enabled" : "Disabled" # Disabled: valid for a new, never-versioned bucket
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "this" {
  bucket = aws_s3_bucket.this.id
  rule {
    id     = "expire-old-objects"
    status = "Enabled"
    filter {}
    expiration {
      days = var.expire_days
    }
  }
}

output "bucket" {
  value = aws_s3_bucket.this.bucket
}
