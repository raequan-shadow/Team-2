
from database import engine
from models import ParkingSession


def migrate_sessions():
    with engine.begin() as connection:
        ParkingSession.__table__.create(
            bind=connection,
            checkfirst=True,
        )

        for index in ParkingSession.__table__.indexes:
            index.create(
                bind=connection,
                checkfirst=True,
            )

    print("Parking sessions table and indexes are ready.")


if __name__ == "__main__":
    migrate_sessions()