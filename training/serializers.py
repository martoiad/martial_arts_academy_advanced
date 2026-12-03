from rest_framework import serializers

from training.models import TrainingSession


class TrainingSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainingSession
        fields = [
            'id',
            'title',
            'martial_art',
            'instructor',
            'date',
            'start_time',
            'end_time',
            'capacity',
            'description',
        ]
        read_only_fields = [
            'instructor',
        ]

    def validate(self, attrs):
        start_time = attrs.get('start_time')
        end_time = attrs.get('end_time')
        capacity = attrs.get('capacity')

        if self.instance:
            start_time = start_time or self.instance.start_time
            end_time = end_time or self.instance.end_time

        if start_time and end_time and end_time <= start_time:
            raise serializers.ValidationError(
                {
                    'end_time': 'End time must be later than start time.'
                }
            )

        if self.instance and capacity is not None:
            if capacity < self.instance.attendees.count():
                raise serializers.ValidationError(
                    {
                        'capacity': 'Capacity cannot be lower than the number of registered attendees.'
                    }
                )

        return attrs