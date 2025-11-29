from flask import Flask, request, jsonify
from marshmallow import Schema, fields, ValidationError, validates_schema
from dal import get, post, pull_db

app = Flask(__name__)


# Define Marshmallow Schema for request and response validation
class DeviceSchema(Schema):
    id = fields.Str(required=True)
    name = fields.Str(required=True)
    location = fields.Str(required=True)
    status = fields.Str(required=True)

    #Use validates_schema for custom validation logic
    @validates_schema(pass_original=True)
    def validate_required_fields(self, data, original_data, **kwargs):
        required_fields = ['id', 'name', 'location', 'status']
        if request.method == 'POST':
            for field in required_fields:
                if field not in original_data:
                    raise ValidationError(f'{field} is required.', field)


device_schema = DeviceSchema()

@app.route('/items/<string:identifier>', methods=['GET', 'PUT', 'DELETE'])
def device(identifier):
    devices_dict = get()

    if request.method == 'GET':
        if identifier not in devices_dict:
            return jsonify({"message": "Device not found"}), 404
        return jsonify(devices_dict[identifier]), 200

    elif request.method == 'PUT':
        try:
            updated_fields = device_schema.load(request.json, partial=True)
        except ValidationError as err:
            return jsonify(err.messages), 400

        if identifier not in devices_dict:
            return jsonify({'message': 'Device not found'}), 404

        updated_device = {**devices_dict[identifier], **updated_fields}
        post(updated_device)
        return jsonify({"message": "Device updated", "updated": updated_device}), 200

    elif request.method == 'DELETE':
        if identifier not in devices_dict:
            return jsonify({'message': 'Device not found'}), 404

        shelf = pull_db()
        del shelf[identifier]
        shelf.sync()
        return jsonify({'message': f"Device {identifier} deleted"}), 200


@app.route('/items', methods=['GET', 'POST'])
def device_inventory():
    if request.method == 'GET':
        return jsonify({"items": get()}), 200

    elif request.method == 'POST':
        try:
            new_device = device_schema.load(request.json)
        except ValidationError as err:
            return jsonify(err.messages), 400

        if not post(new_device):
            return jsonify({"message": "Device with this ID already exists"}), 400

        return jsonify({"Posted a device": new_device}), 201

if __name__ == "__main__":
    app.run("0.0.0.0", port=5000, debug=True)
