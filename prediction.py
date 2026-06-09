def predict_health(
    glucose,
    haemoglobin,
    cholesterol
):

    if (
        glucose > 140 and
        cholesterol > 240
    ):
        return (
            "High risk of Diabetes "
            "and Heart Disease"
        )

    elif glucose > 140:
        return "High Diabetes Risk"

    elif cholesterol > 240:
        return "High Cholesterol Risk"

    elif haemoglobin < 12:
        return "Possible Anemia"

    else:
        return "Healthy"