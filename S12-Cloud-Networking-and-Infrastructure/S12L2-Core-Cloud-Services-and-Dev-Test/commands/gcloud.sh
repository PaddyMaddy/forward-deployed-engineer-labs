# Google Cloud CLI: one project per environment; labels (lowercase) play the role of tags.
gcloud auth login
gcloud projects create paddymaddy-assistant-dev --labels=project=paddymaddy-assistant,environment=dev,costcenter=fde-001
gcloud config set project paddymaddy-assistant-dev
gcloud config set compute/region us-central1
gcloud storage buckets create gs://paddymaddy-dev-artifacts --location=us-central1 --uniform-bucket-level-access --public-access-prevention
gcloud asset search-all-resources --scope=projects/paddymaddy-assistant-dev --query="labels.environment=dev"
