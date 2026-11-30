from datetime import datetime, timezone
from flask import Flask, jsonify, request
from flask_cors import CORS
from sqlalchemy import select

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from database import SessionLocal

from models import ParkingDeck, ParkingSpot, ParkingSession

app = Flask(__name__)

CORS(app, origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173"
])

# Occupancy changes constantly, so browsers must always ask the API for fresh data.
@app.after_request
def disable_api_caching(response):
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


# Handle database errors across the API
@app.errorhandler(SQLAlchemyError)
def handle_database_error(error):
    app.logger.error("Database error: %s", error)

    return jsonify({
        "error": "Database unavailable",
        "message": "Unable to access parking data."
    }), 503


@app.route("/api/health", methods=["GET"])
def health():
    with SessionLocal() as session:
        session.execute(select(1).select_from(ParkingDeck).limit(1)).first()
        session.execute(select(1).select_from(ParkingSpot).limit(1)).first()

    return jsonify({
        "message": "SmartPark API is running!",
        "database": "connected",
        "status": "healthy"
    }), 200


@app.route("/api/decks", methods=["GET"])
def get_decks():
    with SessionLocal() as session:
        decks = session.scalars(
            select(ParkingDeck).order_by(ParkingDeck.id)
        ).all()

        payload = [
            {
                "id": deck.id,
                "name": deck.name,
                "location": deck.location,
                "totalCapacity": deck.total_capacity,
                "occupiedSpaces": (
                    deck.occupied_spaces
                    if deck.is_data_available
                    else None
                ),
                "availableSpaces": deck.available_spaces,
                "occupancy": deck.occupancy,
                "status": deck.status,
                "lastUpdated": deck.last_updated,
                "isDataAvailable": bool(deck.is_data_available),
                "dataType": deck.data_type,
                "sensorStatus": deck.sensor_status,
            }
            for deck in decks
        ]

    return jsonify(payload)


@app.route("/api/spots", methods=["GET"])
def get_spots():
    deck_id = request.args.get("deckId")
    statement = select(ParkingSpot)

    if deck_id:
        statement = statement.where(ParkingSpot.deck_id == deck_id).order_by(
            ParkingSpot.level,
            ParkingSpot.section,
            ParkingSpot.spot_id,
        )
    else:
        statement = statement.order_by(
            ParkingSpot.deck_id,
            ParkingSpot.level,
            ParkingSpot.section,
            ParkingSpot.spot_id,
        )

    with SessionLocal() as session:
        spots = session.scalars(statement).all()

        active_sessions = session.execute(
            select(
                ParkingSession.spot_id,
                ParkingSession.deck_id
            ).where(ParkingSession.ended_at.is_(None))
        ).all()

        active_spots = {
            (spot_id, deck_id)
            for spot_id, deck_id in active_sessions
        }

    return jsonify([
        {
            "spot_id": spot.spot_id,
            "deck_id": spot.deck_id,
            "level": spot.level,
            "section": spot.section,
            "occupied": int(
                bool(spot.occupied)
                or (spot.spot_id, spot.deck_id) in active_spots
            ),
        }
        for spot in spots
    ])

@app.route("/api/sessions", methods=["POST"])
def create_parking_session():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request body"
        }), 400

    spot_id = data.get("spot_id")
    deck_id = data.get("deck_id")

    if (
        not isinstance(spot_id, str)
        or not spot_id.strip()
        or not isinstance(deck_id, str)
        or not deck_id.strip()
    ):
        return jsonify({
            "error": "Valid spot_id and deck_id are required"
        }), 400

    with SessionLocal() as session:
        spot = session.get(ParkingSpot, (spot_id, deck_id))

        if spot is None:
            return jsonify({
                "error": "Parking spot not found"
            }), 404

        if spot.occupied:
            return jsonify({
                "error": "Parking spot is unavailable"
            }), 409

        active_session = session.scalars(
            select(ParkingSession).where(
                ParkingSession.spot_id == spot_id,
                ParkingSession.deck_id == deck_id,
                ParkingSession.ended_at.is_(None)
            )
        ).first()

        if active_session is not None:
            return jsonify({
                "error": "Parking spot has an active session"
            }), 409

        parking_session = ParkingSession(
            spot_id=spot_id,
            deck_id=deck_id,
            started_at=datetime.now(timezone.utc).isoformat(),
            ended_at=None
        )

        
        try:
            session.add(parking_session)
            session.commit()

        except IntegrityError as error:
            session.rollback()

            if (
                "UNIQUE constraint failed: "
                "parking_sessions.spot_id, parking_sessions.deck_id"
                in str(error.orig)
            ):
                return jsonify({
                    "error": "Parking spot has an active session"
                }), 409

            raise

        return jsonify({
            "session_id": parking_session.session_id,
            "spot_id": parking_session.spot_id,
            "deck_id": parking_session.deck_id,
            "started_at": parking_session.started_at,
            "ended_at": parking_session.ended_at
        }), 201

@app.route("/api/sessions/<int:session_id>", methods=["GET"])
def get_parking_session(session_id):
    with SessionLocal() as session:
        parking_session = session.get(ParkingSession, session_id)

        if parking_session is None:
            return jsonify({
                "error": "Parking session not found"
            }), 404

        return jsonify({
            "session_id": parking_session.session_id,
            "spot_id": parking_session.spot_id,
            "deck_id": parking_session.deck_id,
            "started_at": parking_session.started_at,
            "ended_at": parking_session.ended_at
        }), 200

@app.route("/api/sessions/<int:session_id>/end", methods=["PATCH"])
def end_parking_session(session_id):
    with SessionLocal() as session:
        parking_session = session.get(ParkingSession, session_id)

        if parking_session is None:
            return jsonify({
                "error": "Parking session not found"
            }), 404

        if parking_session.ended_at is not None:
            return jsonify({
                "error": "Parking session has already ended"
            }), 409

        parking_session.ended_at = datetime.now(timezone.utc).isoformat()

        session.commit()

        return jsonify({
            "session_id": parking_session.session_id,
            "spot_id": parking_session.spot_id,
            "deck_id": parking_session.deck_id,
            "started_at": parking_session.started_at,
            "ended_at": parking_session.ended_at
        }), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
