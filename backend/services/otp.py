"""Optional OTP hook. No provider is configured, so this never pretends to send a real OTP."""


class OtpService:
    def is_enabled(self) -> bool:
        return False

    def send_code(self, mobile: str) -> None:
        raise RuntimeError("OTP is not configured. Registration uses password authentication only.")
