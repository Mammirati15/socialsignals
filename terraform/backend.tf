terraform {
  required_version = ">= 1.5"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    # Replace ACCOUNT_ID with the value output by terraform/bootstrap
    bucket         = "socialsignals-tfstate-ACCOUNT_ID"
    key            = "socialsignals/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "socialsignals-tfstate-lock"
    encrypt        = true
  }
}
