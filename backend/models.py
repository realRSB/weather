from db import db
from datetime import datetime

class Snapshot(db.Model):
    id = db.Column(db.Integer, primary_key=True) # primary key
    city = db.Column(db.String(255), nullable=False)
    lat = db.Column(db.Float, nullable=False)
    lng = db.Column(db.Float, nullable=False)
    snapshot_type = db.Column(db.String(255), nullable=False)
    snapshot = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_json(self):
        return {
            'id': self.id,
            'city': self.city,
            'lat': self.lat,
            'lng': self.lng,
            'snapshot_type': self.snapshot_type,
            'snapshot': self.snapshot,
            'created_at': self.created_at.isoformat()
        }