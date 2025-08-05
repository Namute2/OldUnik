
#include <avr/delay.h>
#define ITEMS 6

#include <iarduino_OLED.h> // Подключаем библиотеку iarduino_OLED.
iarduino_OLED oled(0x3C); // Объявляем объект myOLED, указывая адрес дисплея на шине I2C: 0x3C или 0x3D.

extern uint8_t SmallFontRus[];

#define CO2_PIN A0


#define MOS_PIN_HUM 6
#define RELAY_PIN 7

#define BIP_PIN 9

#define RED_PIN
#define GRN_PIN

#define UP 4
#define OK 3
#define DW 2
#define HOLDD 200
#define HIGH_STROK 10

#include <DHT.h>      // подключаем библиотеку для датчика
DHT dht(5, DHT11);  // сообщаем на каком порту будет датчик

unsigned long timer1 = 0;
unsigned long  timer_cp = 0;
float float_Data[6], lastfloat_Data[6], maxfloat_Data[6];
int mydata[ITEMS], lastdata[ITEMS]; // Массив для параметров
bool flag = 1;    // Флаг выбора
uint32_t tmr, tmrUp, tmrDw, tmrOk, tmrHum;

int lastPointer;

int period = 500;

bool high_level_hum = 0, high_level_temp = 0, high_level_co2 = 0, high_level_all = 0; //флаг превышения допустимого уровня, ЧП

bool dirF = 0;

bool stHum = 0;
bool stHumVKL = 0;

bool bep_f = 0;

int pointer = 0;

void setup() {
  Serial.begin(9600);
  dht.begin();
  
  Serial.println("Start");
  Serial.print("anal = ");
  Serial.println(analogRead(0));

  
  pinMode(UP, INPUT_PULLUP);
  pinMode(OK, INPUT_PULLUP);
  pinMode(DW, INPUT_PULLUP);

  pinMode(MOS_PIN_HUM, OUTPUT);
  pinMode(RELAY_PIN, OUTPUT);
  /*
  pinMode(RED_PIN, OUTPUT);
  pinMode(GRN_PIN, OUTPUT);
  */
  pinMode(BIP_PIN, OUTPUT);

  digitalWrite(MOS_PIN_HUM, LOW);
  digitalWrite(RELAY_PIN, LOW);
  mydata[0] = 100;
  mydata[1] = 40;
  mydata[3] = 30;
  mydata[5] = 800;

  oled.begin();                                                       // Инициируем работу с дисплеем.
  oled.setFont(SmallFontRus);
  oled.clrScr();

  oled.print   (F("  тек.влаж:"), 0, HIGH_STROK);   // Не забываем про '\n' - символ переноса строки
  oled.print   (F("  max влаж:"), 0, HIGH_STROK * 2);
  oled.print   (F("  тек. t* :"), 0, HIGH_STROK * 3);
  oled.print   (F("  max  t* :"), 0, HIGH_STROK * 4);
  oled.print   (F("  тек. СO2:"), 0, HIGH_STROK * 5);
  oled.print   (F("  max  CO2:"), 0, HIGH_STROK * 6);
  timer1 = millis();
   
}

void loop() {

  if (mydata[0] < mydata[1] && stHum == 0) {
    upHum(1);
    stHum = 1;
    tmrHum = millis();
    stHumVKL = 1;
    high_level_hum = 1;
  }
  if (mydata[0] > mydata[1] && stHum == 1) {
    upHum(0);
    stHum = 0;
    tmrHum = millis();
    stHumVKL = 1;
    high_level_hum = 0;

  }
  if (stHumVKL == 1 && millis() - tmrHum > 3000) {
    stHumVKL = 0;
  }

  if (mydata[2] < mydata[3]) { //обработка температуры
    digitalWrite(RELAY_PIN, HIGH);
    high_level_temp = 1;
  } else {
    digitalWrite(RELAY_PIN, LOW);
    high_level_temp = 0;
  }
  
  if (mydata[4] > mydata[5]) {
    high_level_co2 = 1;
  } else {
    high_level_co2 = 0;
  }

  if (high_level_hum || high_level_temp || high_level_co2)high_level_all = 1;
  else {
    high_level_all = 0;
    noTone(BIP_PIN);
  }


/*
  if (!high_level_all)digitalWrite(GRN_PIN, HIGH);
  else digitalWrite(GRN_PIN, LOW);
*/

  if (millis() - timer_cp > 500 && high_level_all) {
    if (bep_f) {
      tone(BIP_PIN, 1500);
      bep_f = 0;
    } else {
      noTone(BIP_PIN);
      bep_f = 1;
    }
    timer_cp = millis();
  }

  mydata[0] = dht.readHumidity();
  mydata[2] = dht.readTemperature();
  mydata[4] = analogRead(CO2_PIN);


  if (!digitalRead(UP) && millis() - tmrUp > HOLDD) {                // Если кнопку нажали или удерживают
    // Serial.println("up");
    if (flag) {                                       // Если флаг установлен
      pointer = constrain(pointer - 1, 0, ITEMS - 1); // Двигаем указатель в пределах дисплея
    } else {
      Serial.println(mydata[pointer]);// Иначе
      if (pointer == 1)mydata[pointer]++;
      if (pointer == 3)mydata[pointer]++;
      if (pointer == 5)mydata[pointer]++;// Увеличиваем параметр на 1
    }
    tmrUp = millis();
    printPointer(pointer);
  }

  if (!digitalRead(DW) && millis() - tmrDw > HOLDD) {
    // Serial.println("down");
    if (flag) {                                       // Если флаг установлен
      pointer = constrain(pointer + 1, 0, ITEMS - 1); // Двигаем указатель в пределах дисплея
    } else {                                          // Иначе
      if (pointer == 1)mydata[pointer]--;
      if (pointer == 3)mydata[pointer]--;
      if (pointer == 5)mydata[pointer]--;                         // Увеличиваем параметр на 1                                // Уменьшаем параметр на 1
    }
    tmrDw = millis();
    printPointer(pointer);
  }
  if ((!digitalRead(OK) && millis() - tmrOk > HOLDD) && (pointer == 1 || pointer == 3 || pointer == 5)) { // Нажатие на ОК - переключение цели параметр/значение параметра
    //Serial.println("ok");
    flag = !flag;       // Инвертируем флаг
    tmrOk = millis();
    printPointer(pointer);
  }

  if (!stHumVKL) {

    for (int i = 0; i < 6; i++) { // Цикл для вывода параметров (8 строк)
     
      if (mydata[i] != lastdata[i]) {
        if (mydata[i] > 9 &&  mydata[i] < 100 ) {
          oled.print(mydata[i], 80, (i + 1)*HIGH_STROK);
          oled.print(" ", 92, (i + 1)*HIGH_STROK);
        }
        else if (mydata[i] < 10) {
          oled.print(mydata[i], 80, (i + 1)*HIGH_STROK);
          oled.print("  ", 86, (i + 1)*HIGH_STROK);

        }
        else {
          oled.print(mydata[i], 80, (i + 1)*HIGH_STROK);
        }
       lastdata[i] = mydata[i]; // Выводим значение параметра
      }
    }


  }

}


void upHum(bool st) {
  _delay_ms(500);
  if (st) {
    digitalWrite(MOS_PIN_HUM, HIGH);
    _delay_ms(500);
    digitalWrite(MOS_PIN_HUM, LOW);
  } else {
    digitalWrite(MOS_PIN_HUM, HIGH);
    _delay_ms(200);
    digitalWrite(MOS_PIN_HUM, LOW);
    _delay_ms(200);
    digitalWrite(MOS_PIN_HUM, HIGH);
    _delay_ms(200);
    digitalWrite(MOS_PIN_HUM, LOW);
    _delay_ms(200);
  }
}

void printPointer(uint8_t pointer) {
  oled.print(" ", 0, (lastPointer + 1)*HIGH_STROK);

  if (flag) {                      // Если флаг установлен
    //oled.setCursor(0, pointer);    // Указываем на параметр
    oled.print(" ", 0, (lastPointer + 1)*HIGH_STROK);
    oled.print(" ", 105, (lastPointer + 1)*HIGH_STROK);
    oled.print(">", 0, (pointer + 1)*HIGH_STROK);
  } else {                         // Иначе
    // oled.setCursor(100, pointer);   // Указываем на значение параметра
    oled.print(" ", 105, (lastPointer + 1)*HIGH_STROK);
    oled.print("<", 105, (pointer + 1)*HIGH_STROK);
  }
  lastPointer = pointer;
}
