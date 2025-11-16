String getValue(String data, char separator, int index){
  int found = 0;
  int strIndex[] = { 0, -1 };
  int maxIndex = data.length() - 1;

  for (int i = 0; i <= maxIndex && found <= index; i++) {
      if (data.charAt(i) == separator || i == maxIndex) {
          found++;
          strIndex[0] = strIndex[1] + 1;
          strIndex[1] = (i == maxIndex) ? i+1 : i;
      }
  }
  return found > index ? data.substring(strIndex[0], strIndex[1]) : "";
}

void setup() {
  Serial.begin(9600); 
  Serial2.begin(9600); 
  digitalWrite(52,HIGH);
}

void loop() {
   digitalWrite(52,HIGH);
  if (Serial2.available()) { // Nếu có dữ liệu từ cổng nối tiếp mềm
    String data = Serial2.readStringUntil('\n'); // Đọc chuỗi dữ liệu
    Serial.println(data); // In ra chuỗi dữ liệu
    String value1 = getValue(data, ';', 0); // Tách phần tử thứ 0 theo ký tự phân cách ';'
    String value2 = getValue(data, ';', 1); // Tách phần tử thứ 1 theo ký tự phân cách ';'
    Serial.println("door:"+value1); // In ra phần tử thứ 0
    Serial.println("engine:"+value2); // In ra phần tử thứ 1
  }
}
