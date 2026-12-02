from django.db import models



class Response(models.Model):

    demand_id = models.BigIntegerField()
    engineer_id = models.BigIntegerField()

    content = models.TextField()
    recommendation = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Response {self.id} - Demand {self.demand_id}"
