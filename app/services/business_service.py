from app.domain.business import BusinessHours, BusinessInformation, BusinessInformationResponse


class BusinessInformationService:
    def __init__(self) -> None:
        self._information = BusinessInformation(
            name="Bright Smile Dental",
            description="A fictional family dental clinic for the AI receptionist demo.",
            address="123 Wellness Avenue, Springfield",
            phone="+1-555-0100",
            email="hello@brightsmile.example",
            hours=[
                BusinessHours(day="Monday", opens="09:00", closes="17:00"),
                BusinessHours(day="Tuesday", opens="09:00", closes="17:00"),
                BusinessHours(day="Wednesday", opens="09:00", closes="17:00"),
                BusinessHours(day="Thursday", opens="09:00", closes="17:00"),
                BusinessHours(day="Friday", opens="09:00", closes="15:00"),
            ],
            services=["cleaning", "exam", "whitening", "emergency consultation"],
            policies=[
                "Please arrive 10 minutes before your appointment.",
                "Appointments can be changed by contacting the clinic.",
            ],
            appointment_duration_minutes=30,
        )

    async def get_information(self, topic: str | None = None) -> BusinessInformationResponse:
        normalized_topic = topic.strip().lower() if topic else None
        return BusinessInformationResponse(information=self._information, topic=normalized_topic)

