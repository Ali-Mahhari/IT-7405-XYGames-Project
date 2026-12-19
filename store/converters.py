class ObjectIdConverter:
    """URL converter that only matches valid 24-character MongoDB ObjectIds."""

    regex = "[0-9a-fA-F]{24}"

    def to_python(self, value):
        return value

    def to_url(self, value):
        return str(value)