import pytest
from pydantic import ValidationError
from app.main import Image, Prediction

def test_contract():
    assert Image(pixels=[0,16]*32).pixels[1] == 16
    assert Prediction(predicted_digit=7, model_version='1').predicted_digit == 7

@pytest.mark.parametrize('pixels', [[0]*63,[0]*65]+[[v]*64 for v in (-1,17,True,1.2,'0')])
def test_reject(pixels):
    with pytest.raises(ValidationError):
        Image(pixels=pixels)
