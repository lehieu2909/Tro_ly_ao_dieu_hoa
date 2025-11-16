import playsound
from gtts import gTTS
import torch
from sklearn.metrics.pairwise import cosine_similarity
import speech_recognition as sr
from transformers import PhobertTokenizer, AutoModel
import os
import serial 
import time
from threading import Thread

r = sr.Recognizer()
ser = serial.Serial(
        port='COM3',
        baudrate=9600,
        timeout=1)

# Load model
model_name = "vinai/phobert-base-v2"
tokenizer = PhobertTokenizer.from_pretrained(model_name)
model = AutoModel.from_pretrained(model_name)

# Ham phan hoi
def talk(text):
    print("Lyly: "+text)
    tts = gTTS(text=text,lang="vi",slow=False)
    tts.save("sound.mp3")
    playsound.playsound("sound.mp3",True)
    os.remove("sound.mp3")

# Ham nghe
def listen():
    try:
        with sr.Microphone(device_index=0) as source:
            print("Đang nghe...")
            r.adjust_for_ambient_noise(source)
            speech = r.listen(source,timeout=None,phrase_time_limit=2)
            instruction= r.recognize_google(speech,language='vi-VN')
            instruction= instruction.lower()
            time.sleep(0.5)
            return instruction
    except sr.UnknownValueError:
        pass
def door_warning():
    while True:
        if AC==1:
            if door ==2:
                start_time = time.time()
                end_time = time.time() - start_time
                if end_time >=5:
                    talk("Cửa trước bên trái đang mở")
            if door ==3:
                start_time = time.time()
                end_time = time.time() - start_time
                if end_time >= 5:
                    talk("Cửa trước bên phải đang mở")
            if door ==4:
                start_time = time.time()
                end_time = time.time() - start_time
                if end_time >= 5:
                    talk("Cả hai cửa trươc đang mở")
            if door ==5:
                start_time = time.time()
                end_time = time.time() - start_time
                if end_time >= 5:
                    talk("Của sau đang mở")
            if door ==6:
                start_time = time.time()
                end_time = time.time() - start_time
                if end_time >= 5:
                    talk("Cả cửa trước và sau đang mở")


def model_input(text):
    global max_index
    sentence_list = []
    similarity_list = []

    file_path = "/Users/Admin/Downloads/text2.txt"
    with open(file_path, 'r', encoding="utf8") as file:
        for line in file:
            sentence_list.append(line)

    for line in sentence_list:
        input_id1 = tokenizer.encode(text, add_special_tokens=True, return_tensors="pt")
        input_id2 = tokenizer.encode(line, add_special_tokens=True, return_tensors="pt")
        with torch.no_grad():
            embeddings1 = model(input_id1).last_hidden_state.mean(dim=1)
            embeddings2 = model(input_id2).last_hidden_state.mean(dim=1)

        similarity = cosine_similarity(embeddings1, embeddings2)[0][0]
        similarity_list.append(similarity)

    max_index = similarity_list.index(max(similarity_list))
    print(f"cosine similarity:{similarity_list[max_index]:.4f} -- {sentence_list[max_index]}")
    return max_index

def serial_c():

    global engine,temp,AC,max_index,temperature,wind_value,last_mode,IG,door,setpoint
    max_index,temp=255,25


    while True:
        elements= [int(max_index),int(temp)]
        data2=bytearray(elements)
        ser.write(data2)
        ser.flush()


        while ser.in_waiting<5:
            pass
        IG=int(ser.readline().decode("utf-8", "ignore"))
        engine=int(ser.readline().decode("utf-8", "ignore"))
        temperature=int(ser.readline().decode("utf-8", "ignore"))
        AC=int(ser.readline().decode("utf-8", "ignore"))
        wind_value=int(ser.readline().decode("utf-8", "ignore"))
        last_mode=int(ser.readline().decode("utf-8", "ignore"))
        door=int(ser.readline().decode("utf-8", "ignore"))
        print(IG,engine,temperature,AC,wind_value,last_mode,door)
        ser.flush()


def get_instruction():
    talk("Xin chào, tôi có thể giúp gì cho bạn?")
    while True:
        wake = listen()
        st_time=time.time()
        if wake is not None and isinstance(wake, str):
            p = [int(n) for n in wake.split() if n.isdigit()]
        else:
            p = []
        if len(p)>0:
            temp1 = int(p[0])
        print(wake)
        if wake == None:
            talk("Tôi không nghe gì hãy nói lại")
        else:
            request=model_input(wake)
            if request == 4:
                if engine ==0:
                    talk("Xe chưa được khởi động")
                    end_time=time.time()
                    res_time= end_time- st_time
                    print(res_time)
                if engine == 1 and AC == 0:
                    talk("Điều hòa chưa mở")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
                if engine==1 and AC==1:
                    talk("Bạn muốn đặt nhiệt độ bao nhiêu")
                    #temp1=int(listen())
                    temp1=23
                    if 22<temp1<30:
                        talk("Nhiệt độ sẽ được đáp ứng")
                        temp=temp1
                        end_time = time.time()
                        res_time = end_time - st_time
                        print(res_time)
                    if 22>temp1>30:
                        talk(("Vượt ngoài giá trị điều khiển"))
                        end_time = time.time()
                        res_time = end_time - st_time
                        print(res_time)
                    if temp1==temperature:
                        talk("Nhiệt độ đã là"+str(temperature))
                        end_time = time.time()
                        res_time = end_time - st_time
                        print(res_time)
            if request==6 and len(p)>0:
                if temp1<temperature:
                    talk(("Nhiệt độ đã cao hơn"+str(temp1)))
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
                if 22<temp1<30 and temp1>temperature:
                    if engine == 1 and AC == 1:
                        temp = temp1
                        talk("Nhiệt độ sẽ được tăng"+str(temp1))
                        end_time = time.time()
                        res_time = end_time - st_time
                        print(res_time)
                    if engine == 0:
                        talk("Động cơ chưa khởi động")
                    if AC ==0:
                        talk("Điều hòa chưa mở")
                if temp1>30 or temp1<22:
                    talk("ngoài phạm vi điều khiển")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
                if temp1==temperature:
                    talk("nhiệt độ hiện tại đã là"+str(temp1))
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
            if request==7 and len(p)>0:
                if 22<temp1<30 and temp1<temperature:
                    if engine == 1 and AC == 1:
                        temp = temp1
                    if engine == 0:
                        talk("Động cơ chưa khởi động")
                    if AC == 0:
                        talk("Điều hòa chưa mở")
                if 22 > temp1 or temp1 >30:
                    talk("ngoài phạm vi điều khiển")
                if temp1>temperature:
                    talk("Nhiệt độ hiện tại đã thấp hơn"+str(temperature))
                if temp1 == temperature:
                    talk("nhiệt độ hiện tại đã là"+str(temperature))
            if request==6 and len(p)==0:
                    if engine == 1 and AC == 1:
                        if temperature<29:
                            temp = temp+2
                            print(temp)
                            talk("Nhiệt độ sẽ được đáp úng")
                        if temperature==29:
                            talk("Nhiệt độ sẽ được giảm tối thiểu")
                            temp= temp+1
                        if temperature==30:
                            talk("Nhiệt độ đã tối đa")
                            temp=30
                    if engine == 0:
                        talk("Động cơ chưa khởi động")
                    if AC == 0:
                        talk("Điều hòa chưa mở")
            if request==7 and len(p)==0:
                    if engine == 1 and AC == 1:
                        if temperature>23:
                            temp = temp-2
                            print(temp)
                            talk("Nhiệt độ sẽ được đáp úng")
                        if temperature==23:
                            talk("Nhiệt độ sẽ được giảm tối thiểu")
                            temp= temp-1
                        if temperature==22:
                            talk("Nhiệt độ đã tối thiểu")
                            temp=22
                    if engine == 0:
                        talk("Động cơ chưa khởi động")
                    if AC == 0:
                        talk("Điều hòa chưa mở")
            if request == 2:
                if AC==1:
                    talk("điều hòa sẽ được tắt ")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
                if AC==0:
                    talk("điều hòa đã tắt")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
            if request == 3:
                if engine ==1 and AC==0:
                    talk("Điều hòa sẽ mở,bạn muốn đặt nhiệt độ bao nhiêu")
                    temp=25
                    talk("Nhiệt độ sẽ được đáp ứng")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
                if engine ==0:
                    talk("Xe chưa được khởi động")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
                if engine==1 and AC==1:
                    talk("Điều hòa đã được mở")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
            if request ==5:
                talk("Nhiệt độ hiện tại là"+str(temperature))
                end_time = time.time()
                res_time = end_time - st_time
                print(res_time)
            if request == 9:
                if wind_value==0:
                    talk("Quạt gió sẽ được mở")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
                if wind_value == 1 or AC==1:
                    talk("Quạt gió đã mở rồi")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
            if request ==10:
                if wind_value==1 and AC==0:
                    talk("Quạt gió sẽ được tắt")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
                if wind_value==0:
                    talk("Quạt gió đã tắt rồi")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
            if request==11:
                if last_mode == 11:
                    talk("Hướng gió đã lên mặt")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
                if last_mode != 11:
                    talk("Hướng gió sẽ được hướng lên mặt")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
            if request==12:
                if last_mode == 12:
                    talk("Hướng gió đã xuống chân")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
                if last_mode != 12:
                    talk("Hướng gió sẽ được hướng xuống chân")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
            if request==13:
                if last_mode == 13:
                    talk("Hướng gió đã lên mặt và xuống chân")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)
                if last_mode != 13:
                    talk("Hướng gió sẽ được hướng lên mặt và xuống chân")
                    end_time = time.time()
                    res_time = end_time - st_time
                    print(res_time)


    
thread1 = Thread(target=serial_c)
#thread2 = Thread(target=door_warning())
thread1.start()
get_instruction()

   
    






