from flask import Flask, request
from flask_restful import Resource, Api, abort
from datetime import datetime

app = Flask(__name__)
api = Api(app)


events = {}
current_id = 1


def validate_date_format(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def get_event_or_404(event_id):
    if event_id not in events:
        abort(404, message=f"Event {event_id} not found")
    return events[event_id]


class EventListResource(Resource):
    def get(self):
        return list(events.values()), 200

    def post(self):
        global current_id
        data = request.get_json()


        if not data or not data.get("name") or not data.get("date") or not data.get("location"):
            abort(400, message="Fields 'name', 'date', and 'location' are required")

        if not validate_date_format(data["date"]):
            abort(400, message="Date must be in YYYY-MM-DD format")

        event = {
            "id": current_id,
            "name": data["name"],
            "date": data["date"],
            "location": data["location"]
        }

        events[current_id] = event
        current_id += 1
        return event, 201



class EventResource(Resource):
    def get(self, id):
        return get_event_or_404(id), 200

    def put(self, id):
        event = get_event_or_404(id)
        data = request.get_json()

        if "name" in data:
            event["name"] = data["name"]

        if "date" in data:
            if not validate_date_format(data["date"]):
                abort(400, message="Date must be in YYYY-MM-DD format")
            event["date"] = data["date"]

        if "location" in data:
            event["location"] = data["location"]

        return event, 200

    def delete(self, id):
        get_event_or_404(id)
        del events[id]
        return {"message": f"Event {id} deleted"}, 200



api.add_resource(EventListResource, "/events")
api.add_resource(EventResource, "/events/<int:id>")


if __name__ == "__main__":
    app.run(debug=True)
