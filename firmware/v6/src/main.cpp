#include <Arduino.h>
#include <HTTPClient.h>
#include <WiFi.h>
#include <Preferences.h>
#include "receiver.hpp"

struct Packet { pod::State state; uint32_t received; };
QueueHandle_t inbox;
pod::Receiver receiver;
Preferences settings;
String key;

void fetch(void*){
    for(;;){
        if(WiFi.status()==WL_CONNECTED){
            HTTPClient http;
            WiFiClient client;
            http.setTimeout(350);
            http.setConnectTimeout(350);
            http.setReuse(false);
            http.begin(client,"http://192.168.4.1/state");
            if(http.GET()==200 && http.getSize()>0 && http.getSize()<140){
                char buf[140];
                const size_t n=http.getSize();
                Packet p;
                client.setTimeout(1);
                if(client.readBytes(buf,n)==n && pod::parse({buf,n},p.state)){
                    p.received=millis();
                    xQueueOverwrite(inbox,&p);
                }
            }
            http.end();
        }
        vTaskDelay(pdMS_TO_TICKS(120));
    }
}

// Factory adapter boundary. USB CDC monitor only. No GPIO or HV control.
void present(const pod::Frame& f){
    Serial.printf("WL6,%s,%u\n",f.digits,unsigned(f.light));
}
void setup(){
    Serial.begin(115200);
    settings.begin("wl60",false);
    key=settings.getString("wifi","");
    inbox=xQueueCreate(1,sizeof(Packet));
    if(key.length()==16 && inbox){
        WiFi.persistent(false);
        WiFi.mode(WIFI_STA);
        WiFi.setAutoReconnect(true);
        WiFi.begin("Worldline-56",key.c_str());
        xTaskCreate(fetch,"state",8192,nullptr,1,nullptr);
    }
}
void provision(){
    static char buf[20];
    static size_t n=0;
    while(Serial.available()){
        char c=Serial.read();
        if(c=='\r')continue;
        if(c!='\n'){if(n<sizeof(buf))buf[n++]=c;continue;}
        bool ok=n==18 && buf[0]=='K' && buf[1]=='=';
        for(size_t i=2;i<n;i++)ok=ok && isxdigit((unsigned char)buf[i]);
        n=0;
        if(ok){
            buf[18]=0;
            if(settings.putString("wifi",buf+2)==16)ESP.restart();
        }
    }
}
void loop(){
    provision();
    static pod::Frame old{};
    static uint32_t sent=0,check=0;
    Packet p;
    if(inbox && xQueueReceive(inbox,&p,0)==pdTRUE){
        auto now=millis();
        auto lag=uint32_t(now-p.received);
        p.state.elapsed+=min(lag,uint32_t(wl::last_stop_ms-p.state.elapsed));
        receiver.update(p.state,now);
    }
    auto now=millis();
    if(key.length()==16 && now-check>=10000){
        check=now;
        if(WiFi.status()!=WL_CONNECTED)WiFi.reconnect();
    }
    auto f=receiver.sample(now);
    if(strcmp(f.digits,old.digits) || old.light!=f.light || now-sent>=1000){
        present(f);old=f;sent=now;
    }
    delay(4);
}
