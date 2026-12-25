# AWS CLI v2: the same environment, from a terminal. Profiles keep accounts apart (one account per environment).
aws configure sso                                   # once: sign in through IAM Identity Center, profile names below
aws sts get-caller-identity --profile paddymaddy-dev
aws ec2 describe-regions --query "Regions[].RegionName" --output table --profile paddymaddy-dev
aws s3 ls --profile paddymaddy-dev
aws resourcegroupstaggingapi get-resources --tag-filters Key=Environment,Values=dev --query "ResourceTagMappingList[].ResourceARN" --profile paddymaddy-dev
aws ssm get-parameters-by-path --path /paddymaddy/dev --profile paddymaddy-dev
