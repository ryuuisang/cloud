from flask import Flask, render_template,request,redirect,url_for,session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash,check_password_hash
import requests
from models import db,User
from pyowm import OWM

OWM_API_KEY = "d7d273a8c29fcc6b4b7cd88e80d8ff06"
owm = OWM(OWM_API_KEY)
mgr = owm.weather_manager()

def get_location_by_address(address_name, api_key):
    url = "https://dapi.kakao.com/v2/local/search/address.json"

    headers = {
        "Authorization": f"KakaoAK {api_key}"
    }

    params = {
        "query": address_name
    }

    try:

        response = requests.get(url, headers=headers, params=params)

        if response.status_code == 200:
            data = response.json()

            if data["documents"]:
                place = data["documents"][0]

                return {
                    "success": True,
                    "address": place["address_name"],
                    "latitude": float(place["y"]),   
                    "longitude": float(place["x"])   
                }

            return {
                "success": False,
                "message": "검색 결과가 없습니다."
            }

        return {
            "success": False,
            "message": f"API 요청 실패 ({response.status_code})"
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"오류 발생: {str(e)}"
        }
def weatherimg_owm(code):
    if code == 800:
        return "sunny.png"

    elif 801 <= code <= 804:
        return "cloudy.png"

    elif 701 <= code <= 781:
        return "fog.png"

    elif 300 <= code <= 321:
        return "rain.png"

    elif 500 <= code <= 531:
        return "rain.png"

    elif 600 <= code <= 622:
        return "snow.png"

    elif 200 <= code <= 232:
        return "eclipse.png"

    return "sunny.png"
        
def get_weather(lat, lon):
    try:
        observation = mgr.weather_at_coords(lat, lon)
        weather_data = observation.weather

        temp_dict = weather_data.temperature('celsius')
        wind_dict = weather_data.wind()

        code = weather_data.weather_code

        weather = {
            "status": weather_data.status,
            "detailed_status": weather_data.detailed_status,
            "temp": temp_dict.get("temp"),
            "temp_max": temp_dict.get("temp_max"),
            "temp_min": temp_dict.get("temp_min"),
            "humidity": weather_data.humidity,
            "windspeed": wind_dict.get("speed"),
            "image": weatherimg_owm(code)
        }

        return weather

    except Exception as e:
        print("날씨 API 오류:", e)
        return None
app= Flask(__name__)
app.secret_key="secret-key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route("/")
@app.route("/home")
def home():
    if 'user' in session:
        return redirect(url_for('successlogin'))
    return render_template('home.html') 

@app.route('/signup',methods=['GET','POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])

        home_location = request.form['home_location']   

        if User.query.filter_by(username=username).first():
            return  f"""
          <h1>이미 존재하는 사용자</h1>
          <a href='/signin'>로그인 하러가기</a>
          """
        
        new_user = User(username=username,password= password,home_location=home_location)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('signin'))
    return render_template('signup.html')

@app.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()

        if user and check_password_hash(user.password, request.form['password']):
            session['user'] = user.username
            return redirect(url_for('successlogin'))

        return """
        <h1>로그인 실패</h1>
        <a href='/home'>홈으로</a>
        """

    return render_template('signin.html')

@app.route('/logout')
def logout():
    session.pop('user',None)
    return redirect(url_for('home'))

KAKAO_API_KEY = "8604ebe13fe641fae154279cfe82a3ff"

@app.route('/successlogin')
def successlogin():
    if 'user' not in session:
        return redirect(url_for('home'))

    user = User.query.filter_by(username=session['user']).first()

   
    home_location = user.home_location
    print(home_location)
    
    location_result = get_location_by_address(home_location, KAKAO_API_KEY)

    if not location_result["success"]:
        return render_template(
            'successlogin.html',
            user=user,
            error=location_result["message"]
        )

    lat = location_result["latitude"]
    lon = location_result["longitude"]

    print(lat,lon)

  
    weather = get_weather(lat, lon)
    print(weather)

    return render_template(
        'successlogin.html',
        user=user,
        location=location_result["address"],
        weather=weather
    )


@app.route('/weather/search')
def weather_search():
    if 'user' not in session:
        return redirect(url_for('home'))

    user = User.query.filter_by(username=session['user']).first()

    if user is None:
        return redirect(url_for('home'))

    search_location_name = request.args.get('location', '').strip()

    print("검색한 지역:", search_location_name)

    if not search_location_name:
        return render_template(
            'successlogin.html',
            user=user,
            error="검색할 지역을 입력해주세요.",
            weather_title="날씨 정보"
        )

   
    search_location_result = get_location_by_address(
        search_location_name,
        KAKAO_API_KEY
    )

    if not search_location_result["success"]:
        return render_template(
            'successlogin.html',
            user=user,
            error=search_location_result["message"],
            weather_title="날씨 정보"
        )

    search_lat = search_location_result["latitude"]
    search_lon = search_location_result["longitude"]

    print("검색 지역 좌표:", search_lat, search_lon)

    
    search_weather = get_weather(search_lat, search_lon)

    print("검색 지역 날씨:", search_weather)

    if search_weather is None:
        return render_template(
            'successlogin.html',
            user=user,
            error="검색 지역 날씨 정보를 가져오지 못했습니다.",
            weather_title="날씨 정보"
        )

   
    return render_template(
        'successlogin.html',
        user=user,
        location=search_location_result["address"],
        weather=search_weather,
        weather_title="검색 지역 날씨"
    )
if __name__ == "__main__":
    app.run(host='0.0.0.0',port=5000)
