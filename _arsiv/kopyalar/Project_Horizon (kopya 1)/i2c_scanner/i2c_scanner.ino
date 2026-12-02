#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(115200);
  Serial.println("\nI2C Tarayıcı Başlıyor...");
}

void loop() {
  byte error, address;
  int nDevices = 0;
  Serial.println("Taranıyor...");
  
  for(address = 1; address < 127; address++ ) {
    Wire.beginTransmission(address);
    error = Wire.endTransmission();
    
    if (error == 0) {
      Serial.print("I2C cihazi bulundu: 0x");
      if (address < 16) Serial.print("0");
      Serial.println(address, HEX);
      nDevices++;
    }
  }
  
  if (nDevices == 0) {
    Serial.println("I2C cihazi bulunamadi.");
  } else {
    Serial.println("Tarama tamamlandi.\n");
  }
  delay(5000);
}
