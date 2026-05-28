from django import forms
from .models import Flashcard, Lesson, Language


class FlashcardAdminForm(forms.ModelForm):
    # fake field (NOT stored in DB)
    language = forms.ModelChoiceField(
        queryset=Language.objects.all(),
        required=False
    )

    class Meta:
        model = Flashcard
        fields = "__all__"


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["lesson"].queryset = Lesson.objects.none()

        # If admin is selecting language in form
        if "language" in self.data:
            try:
                language_id = int(self.data.get("language"))

                self.fields["lesson"].queryset = Lesson.objects.filter(
                    module__language_id=language_id
                )
            except (ValueError, TypeError):
                pass

        # Editing existing flashcard
        elif self.instance.pk:
            lesson = self.instance.lesson
            self.fields["language"].initial = lesson.module.language

            self.fields["lesson"].queryset = Lesson.objects.filter(
                module__language=lesson.module.language
            )