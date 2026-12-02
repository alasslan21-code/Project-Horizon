#include <Wire.h>

const int MPU = 0x68;
int16_t AcX, AcY, AcZ;

void setup() {
  Wire.begin();
  Wire.beginTransmission(MPU);
  Wire.write(0x6B);
  Wire.write(0);
  Wire.endTransmission(true);
  Serial.begin(115200);
}

void loop() {
  Wire.beginTransmission(MPU);
  Wire.write(0x3B);
  Wire.endTransmission(false);
  Wire.requestFrom(MPU, 6, true);
  
  AcX = Wire.read()<<8|Wire.read();
  AcY = Wire.read()<<8|Wire.read();
  AcZ = Wire.read()<<8|Wire.read();
  
  // (float) dönüşümü ile integer taşmasını engelliyoruz
  float pitch = -(atan2(AcX, sqrt((float)AcY*AcY + (float)AcZ*AcZ))*180.0)/M_PI;
  float roll = (atan2(AcY, AcZ)*180.0)/M_PI;
  
  Serial.print(roll);
  Serial.print(",");
  Serial.println(pitch);
  
  delay(30);
}
