from django import forms
from .models import Announcement, Category


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ["category", "title", "message"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 5}),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if len(title) < 5:
            raise forms.ValidationError(
                "Title must contain at least 5 characters."
            )
        return title

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise forms.ValidationError(
                "Message must contain at least 10 characters."
            )
        return message


class AnnouncementMoveForm(forms.Form):
    destination_category = forms.ModelChoiceField(
        queryset=Category.objects.order_by("name"),
        label="Destination category",
    )


class AnnouncementCreateForm(forms.Form):
    category = forms.ModelChoiceField(queryset=Category.objects.all())
    title = forms.CharField(max_length=120)
    message = forms.CharField(widget=forms.Textarea)
