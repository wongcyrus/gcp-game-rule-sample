variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_pubsub_schema" "main" {
  name = "{{schema_id}}"
  type = "AVRO"
  definition = jsonencode({
    type = "record"
    name = "OrderEvent"
    fields = [
      {
        name = "order_id"
        type = "string"
      },
      {
        name = "amount"
        type = "double"
      },
      {
        name = "currency"
        type = "string"
      }
    ]
  })
}

resource "google_pubsub_topic" "main" {
  name = "{{topic_name}}"

  schema_settings {
    schema   = google_pubsub_schema.main.id
    encoding = "BINARY"
  }
}
