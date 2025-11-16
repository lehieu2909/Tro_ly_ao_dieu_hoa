#include <Arduino.h>
#include <ESP32CAN.h>
#include <CAN_config.h>

// Biến toàn cục
int rpm = 0, SPD = 0;
int enginestatus = 0, door = 0;
CAN_device_t CAN_cfg;              // CAN Config
unsigned long previousMillis = 0, previousMillis2=0;   // Lưu thời gian cuối cùng gửi tin nhắn CAN
unsigned long sendInterval = 5;   // Tăng khoảng thời gian gửi tin9 nhắn CAN
const int rx_queue_size = 10;       // Kích thước hàng đợi nhận

// Gửi yêu cầu CAN cho PID 0x0C (RPM)
void CanRequest() {
    CAN_frame_t tx_frame1;  
    tx_frame1.FIR.B.FF = CAN_frame_std;
    tx_frame1.MsgID = 0x7DF;
    tx_frame1.FIR.B.DLC = 8;
    tx_frame1.data.u8[0] = 0x02;
    tx_frame1.data.u8[1] = 0x01;
    tx_frame1.data.u8[2] = 0x0C;
    tx_frame1.data.u8[3] = 0x00;
    tx_frame1.data.u8[4] = 0x00;
    tx_frame1.data.u8[5] = 0x00;
    tx_frame1.data.u8[6] = 0x00;
    tx_frame1.data.u8[7] = 0x00;
    ESP32Can.CANWriteFrame(&tx_frame1);
}

// Nhận phản hồi cho tín hiệu RPM từ CAN sau khi gửi yêu cầu
void CanRespondForRPM() {
    CAN_frame_t rx_frame1;
    if (xQueueReceive(CAN_cfg.rx_queue, &rx_frame1, 3 * portTICK_PERIOD_MS) == pdTRUE) {
        if (rx_frame1.FIR.B.FF == CAN_frame_std && rx_frame1.MsgID == 0x7E8) {
            rpm = ((rx_frame1.data.u8[3] * 256) + rx_frame1.data.u8[4]) / 4;  // Chuyển đổi thành RPM
            enginestatus = (rpm > 0) ? 1 : 0;
        }
    }
}

// Nhận tín hiệu cửa từ CAN (tự động mà không cần gửi yêu cầu)
void CanRespondForDoor() {
    CAN_frame_t rx_frame1;
    if (xQueueReceive(CAN_cfg.rx_queue, &rx_frame1, 3 * portTICK_PERIOD_MS) == pdTRUE) {
        if (rx_frame1.FIR.B.FF == CAN_frame_std && rx_frame1.MsgID == 1568) {
            char code = rx_frame1.data.u8[5];
            if (code == 64) {
                door = 1; // Tất cả cửa đóng
            } else if (code == 96) {
                door = 2; // Cửa trước bên trái mở
            } else if (code == 80) {
                door = 3; // Cửa trước bên phải mở
            } else if (code == 112) {
                door = 4; // Cả 2 cửa trước mở
            } else if (code == 76) {
                door = 5; // Cửa sau mở
            } else if (code == 124 || code == 92) {
                door = 6; // Cả cửa trước và sau mở
            }
        }
    }
}

void setup() {
    // Cấu hình Serial
    Serial.begin(9600);  // UART với tốc độ baud 9600

    // Cấu hình CAN
    CAN_cfg.speed = CAN_SPEED_1000KBPS;
    CAN_cfg.tx_pin_id = GPIO_NUM_5;
    CAN_cfg.rx_pin_id = GPIO_NUM_4;
    CAN_cfg.rx_queue = xQueueCreate(rx_queue_size, sizeof(CAN_frame_t));
    ESP32Can.CANInit();
    pinMode(9, OUTPUT);  // LED cho cửa
    pinMode(10, OUTPUT); // LED cho động cơ
}

void loop() {
    // Gửi yêu cầu tín hiệu RPM mỗi 10ms
    if (millis() - previousMillis >= 10) {
        CanRequest();            // Gửi yêu cầu tín hiệu động cơ (RPM)
        CanRespondForRPM();       // Nhận phản hồi tín hiệu động cơ
        previousMillis = millis();
    }
    CanRespondForDoor();
    // Gửi dữ liệu qua Serial mỗi giây
    if (millis() - previousMillis2 >= 1000) {  
       String data = String(door) + ";" + String(enginestatus) + "\n"; 
        Serial.println(data); // Gửi dữ liệu qua Serial
        previousMillis2 = millis();
    }
    // Điều khiển đèn LED theo trạng thái cửa và động cơ
    digitalWrite(9, (door != 1) ? HIGH : LOW);         // LED cho cửa
    digitalWrite(10, (enginestatus == 1) ? HIGH : LOW); // LED cho động cơ
}
