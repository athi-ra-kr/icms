from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.utils.dateparse import parse_date
from django.core.paginator import Paginator
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from .models import Institution, Student
from django.http import JsonResponse

# === LOGIN ===
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Institution, Student

def log(request):
    if request.method == 'POST':
        login_type = request.POST.get('loginType')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if login_type == 'administrator':
            if email == 'icomvidya123@gmail.com' and password == 'icomvidya':
                request.session['user_type'] = 'admin'
                request.session['admin_name'] = 'Admin'
                return redirect('admindashboard')
            else:
                messages.error(request, "Invalid admin credentials")

        elif login_type == 'institute':
            try:
                institute = Institution.objects.get(email=email, password=password)
                request.session['user_type'] = 'institute'
                request.session['institution_id'] = institute.id
                request.session['institution_name'] = institute.name
                request.session['email'] = email
                return redirect('institutedashboard')
            except Institution.DoesNotExist:
                messages.error(request, "Invalid institution credentials")

        elif login_type == 'student':
            try:
                student = Student.objects.get(email=email, password=password)
                request.session['user_type'] = 'student'
                request.session['email'] = student.email  # ✅ Make sure this is saved
                request.session['student_name'] = student.name
                request.session['institution_name'] = student.institution.name
                return redirect('studentdashboard')
            except Student.DoesNotExist:
                messages.error(request, "Invalid student credentials")

    return render(request, 'log.html')

# === DASHBOARDS ===
def admindashboard(request):
    if request.session.get('user_type') != 'admin':
        return redirect('log')
    institutions = Institution.objects.all()
    return render(request, 'admindashboard.html', {
        'admin_name': request.session.get('admin_name'),
        'institutions': institutions
    })


def institutedashboard(request):
    if request.session.get('user_type') != 'institute':
        return redirect('log')

    institution = get_logged_in_institution(request)

    if request.method == 'POST':
        student_name = request.POST.get('name')
        student_email = request.POST.get('email')
        student_id = request.POST.get('student_id')
        student_password = request.POST.get('password')

        if Student.objects.filter(email=student_email).exists():
            messages.error(request, "Email already exists.")
        elif Student.objects.filter(student_id=student_id).exists():
            messages.error(request, "Student ID already exists.")
        elif Student.objects.filter(institution=institution).count() >= institution.student_limit:
            messages.error(request, "Student limit reached.")
        else:
            Student.objects.create(
                institution=institution,
                name=student_name,
                email=student_email,
                student_id=student_id,
                password=student_password
            )
            messages.success(request, "Student added successfully.")
            return redirect('institutedashboard')

    students = Student.objects.filter(institution=institution)

    return render(request, 'institutedashboard.html', {
        'institution': institution,
        'students': students
    })


def studentdashboard(request):
    if request.session.get('user_type') != 'student':
        return redirect('log')

    return render(request, 'studentdashboard.html', {
        'student_name': request.session.get('student_name'),
        'institution_name': request.session.get('institution_name')
    })


# === HELPER ===
def get_logged_in_institution(request):
    institution_id = request.session.get('institution_id')
    if not institution_id:
        raise Exception("Institution ID not found in session.")
    return get_object_or_404(Institution, id=institution_id)


# === STUDENT CRUD ===
def student_list(request):
    institution = get_logged_in_institution(request)
    # Order by 'id' ascending for first come first serve (earliest added first)
    students_queryset = Student.objects.filter(institution=institution).order_by('id')

    paginator = Paginator(students_queryset, 8)  # 8 students per page
    page_number = request.GET.get('page')
    students_page = paginator.get_page(page_number)

    # Mask passwords for display
    for student in students_page:
        student.masked_password = '*' * len(student.password)

    return render(request, 'student_list.html', {'students': students_page})


def student_add(request):
    if request.method == 'POST':
        institution = get_logged_in_institution(request)
        name = request.POST.get('name')
        email = request.POST.get('email')
        student_id = request.POST.get('student_id')
        password = request.POST.get('password')

        # AJAX request
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            if Student.objects.filter(email=email).exists():
                return JsonResponse({'success': False, 'error': 'Email already exists.'})
            elif Student.objects.filter(student_id=student_id).exists():
                return JsonResponse({'success': False, 'error': 'Student ID already exists.'})
            elif Student.objects.filter(institution=institution).count() >= institution.student_limit:
                return JsonResponse({'success': False, 'error': 'Student limit reached.'})
            else:
                Student.objects.create(
                    institution=institution,
                    name=name,
                    email=email,
                    student_id=student_id,
                    password=password
                )
                return JsonResponse({'success': True})

        # Fallback for non-AJAX POST (form submission)
        if Student.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
        elif Student.objects.filter(student_id=student_id).exists():
            messages.error(request, "Student ID already exists.")
        elif Student.objects.filter(institution=institution).count() >= institution.student_limit:
            messages.error(request, "Student limit reached.")
        else:
            Student.objects.create(
                institution=institution,
                name=name,
                email=email,
                student_id=student_id,
                password=password
            )
            messages.success(request, 'Student added successfully.')
            return redirect('student_list')

    return render(request, 'student_form.html')


# views.py

from django.shortcuts import get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Student

@require_POST
def edit_password(request, pk):
    institution = get_logged_in_institution(request)
    student = get_object_or_404(Student, pk=pk, institution=institution)

    new_password = request.POST.get('password', '').strip()

    if not new_password:
        return JsonResponse({'success': False, 'error': 'Password cannot be empty.'}, status=400)

    try:
        student.password = new_password
        student.save()
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


def student_delete(request, pk):
    institution = get_logged_in_institution(request)
    student = get_object_or_404(Student, pk=pk, institution=institution)
    student.delete()
    messages.success(request, 'Student deleted successfully.')
    return redirect('student_list')


# === INSTITUTION MANAGEMENT ===
def institution_list(request):
    institutions = Institution.objects.all().order_by('-id')
    for inst in institutions:
        inst.masked_password = '*' * len(inst.password)
    paginator = Paginator(institutions, 8)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, 'institution_list.html', {'page_obj': page_obj})


def add_institution(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        student_limit = request.POST.get('student_limit')
        validity = request.POST.get('validity')

        if not all([name, email, password, student_limit, validity]):
            return JsonResponse({'success': False, 'error': 'All fields are required.'})

        try:
            student_limit = int(student_limit)
        except ValueError:
            return JsonResponse({'success': False, 'error': 'Student limit must be an integer.'})

        Institution.objects.create(
            name=name,
            email=email,
            password=password,
            student_limit=student_limit,
            validity=parse_date(validity)
        )
        return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'error': 'Invalid request method.'})


def edit_institution(request, pk):
    institution = get_object_or_404(Institution, pk=pk)
    if request.method == 'POST':
        institution.name = request.POST.get('name')
        institution.email = request.POST.get('email')
        institution.password = request.POST.get('password')
        institution.student_limit = request.POST.get('student_limit')
        institution.validity = parse_date(request.POST.get('validity'))

        if not all([institution.name, institution.email, institution.password, institution.student_limit, institution.validity]):
            return JsonResponse({'success': False, 'error': 'All fields are required.'})

        try:
            institution.student_limit = int(institution.student_limit)
        except ValueError:
            return JsonResponse({'success': False, 'error': 'Student limit must be an integer.'})

        institution.save()
        return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'error': 'Invalid request method.'})


def delete_institution(request, pk):
    institution = get_object_or_404(Institution, pk=pk)
    if request.method == 'POST':
        institution.delete()
    return redirect('institution_list')


def institution_count(request):
    count = Institution.objects.count()
    return JsonResponse({'count': count})



def goodsandservicetax(request):
    return render(request,'goodsandservicetax.html')


from django.shortcuts import render, get_object_or_404
from .models import CourseTopic, CourseContent

def course_overview(request):
    topics = CourseTopic.objects.order_by('order')
    selected_topic = topics.first()
    content = CourseContent.objects.filter(topic=selected_topic).first()
    
    previous_topic = None
    next_topic = None
    if selected_topic:
        current_index = list(topics).index(selected_topic)
        if current_index > 0:
            previous_topic = topics[current_index - 1]
        if current_index < len(topics) - 1:
            next_topic = topics[current_index + 1]

    return render(request, 'course_overview.html', {
        'topics': topics,
        'selected_topic': selected_topic,
        'content': content,
        'previous_topic': previous_topic,
        'next_topic': next_topic
    })


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Student, CourseTopic, CourseContent, TaskProgress

def course_topic_detail(request, topic_id):
    # Ensure only logged-in students can access
    if request.session.get('user_type') != 'student':
        messages.error(request, "You must be logged in as a student.")
        return redirect('log')

    email = request.session.get('email')
    if not email:
        messages.error(request, "Student session missing. Please log in again.")
        return redirect('log')

    try:
        student = Student.objects.get(email=email)
    except Student.DoesNotExist:
        messages.error(request, "No Student matches the given session.")
        return redirect('log')

    selected_topic = get_object_or_404(CourseTopic, id=topic_id)
    content = CourseContent.objects.filter(topic=selected_topic).first()
    topics = CourseTopic.objects.all().order_by('order')

    task_progress = TaskProgress.objects.filter(student=student, topic=selected_topic).first()

    return render(request, 'course_overview.html', {
        'selected_topic': selected_topic,
        'content': content,
        'topics': topics,
        'task_progress': task_progress,
    })

def gov(request):
    topic_id = request.GET.get('topic_id')
    # Render or process task logic here if needed
    return render(request, 'gov.html')  # or redirect('/course/') if needed

def gstq(request):
    return render(request,'gstq1.html')

# views.py
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
import json
import random

# Sample data for dropdowns (you can modify these as needed)
STATES_DISTRICTS = {
    'Andhra Pradesh':['Anantapur', 'Chittoor' , 'East Godavari' , 'Krishna' , 'kurnool' , 'Nellore' , 'Prakasam' , 'Srikakulam' , 'Viskhapattanam' , 'Vizianagaram' , 'West Godavari' , 'YSR Kadapa'] ,
    'Arunachal Pradesh':['Tawng' ,'West Kameng' ,' East Kameng' , 'Papum Pare' ,'Kurung Kumey','Kra Daadi' , 'Lower Subansiri', 'Upper Subansiri' , 'West Siang' , 'East Siang' , 'Siang' , 'Upper Sing' , 'Lower Sing' ,'Dibing Valley' , 'Anjaw' , 'Lohit' ,'Namasai', 'Changlang' , 'Tirap' , 'Longding' ],
    'Assam':['Baksa' , 'Barpeta' , 'Biswanath' , 'Bongaigaon' , 'Cachar' , 'Charaideo' , 'Chirang' , 'Darrang' , 'Dhemaji' , 'Dhubri' , 'Dibrugarh' , 'Dima Hasao (formerly North Cachar Hills)' , 'Goalpara' , 'Golaghat' , 'Hailakandi' , 'Hojai' , 'Jorhat' , 'Kamrup' , 'Kamrup Metropolitan' , 'Karbi Anglong' , 'Karimganj' , 'Kokrajhar' , 'Lakhimpur' , 'Majuli ' , 'Morigaon' , 'Nagaon' , 'Nalbari' , 'Sivasagar' , 'onitpur' , 'South Salmara-Mankachar' , 'Tinsukia' , 'Udalguri' , 'West Karbi Anglong' , 'Tamulpur' , 'Bajali'],
    'Bihar':['Patna' , 'Nalanda' , 'Bhojpur' , 'Buxar' , 'Rohtas' , 'Muzaffarpur' , 'Vaishali' , 'Sitamarhi' , 'Sheohar' , 'East Champaran (Motihari)' , 'West Champaran (Bettiah)' , 'Darbhanga' , 'Madhubani' , 'Samastipur' , 'Saharsa' , 'Supaul' , 'Madhepura' , 'Purnia' , 'Araria' , 'Kishanganj' , 'Katihar' ,'Bhagalpur' , 'anka' , 'Munger' , 'Jamui' , 'Lakhisarai' , 'Sheikhpura' , 'GayaNawada' , 'Aurangabad' ,'Jehanabad', 'Arwal', 'Saran (Chhapra)', 'Siwan' , 'Gopalganj'],
    'Chhattisgarh':['Balod','Baloda Bazar','Balrampur','Bastar','Bemetara','Bijapur','Bilaspur','Dantewada (South Bastar)','Dhamtari','Durg','Gariaband','Gaurela-Pendra-Marwahi','Janjgir-Champa','Jashpur','Kabirdham (Kawardha)','Kanker (North Bastar)','Kondagaon','Korba','Koriya','Mahasamund','Mungeli','Narayanpur','Raigarh','Raipur','Rajnandgaon','Sukma','Surajpur','Surguja','Sarangarh-Bilaigarh','Khairagarh-Chhuikhadan-Gandai','Manendragarh-Chirmiri-Bharatpur','Mohla-Manpur-Ambagarh Chowki'],
    'Goa':['North Goa','South Goa'],
    'Gujarat':['Ahmedabad','Amreli','Anand','Aravalli','Banaskantha (Palanpur)','Bharuch','Bhavnagar','Botad','Chhota Udaipur', 'Dahod','Dang (Ahwa)','Devbhoomi Dwarka','Gandhinagar','Gir Somnath', 'Jamnagar','Junagadh','Kheda (Nadiad)','Kutch (Bhuj)','Mahisagar','Mehsana','Morbi','Narmada (Rajpipla)','Navsari','Panchmahal (Godhra)','Patan','Porbandar','Rajkot','Sabarkantha (Himmatnagar)','Surat','Surendranagar','Tapi (Vyara)','Vadodara','Valsad'],	
    'Haryana':['Ambala','Bhiwani','Charkhi Dadri','Faridabad','Fatehabad','Gurugram','Hisar','Jhajjar','Jind','Kaithal','Karnal','Kurukshetra','Mahendragarh','Nuh','Palwal','Panchkula','Panipat','Rewari','Rohtak','Sirsa','Sonipat','Yamunanagar'],	
    'Himachal Pradesh':['Bilaspur','Chamba','Hamirpur','Kangra','Kinnaur','Kullu','Lahaul and Spiti','Mandi','Shimla','Sirmaur','Solan','Una'],	
    'Jharkhand':['Bokaro','Chatra','Deoghar','Dhanbad', 'Dumka','East Singhbhum','Garhwa','Giridih','Godda','Gumla','Hazaribagh','Jamtara','Khunti','Koderma','Latehar','Lohardaga', 'Pakur','Palamu','Ramgarh','Ranchi','Sahebganj','Seraikela Kharsawan','Simdega','West Singhbhum'],
    'Karnataka': [ 'Bagalkot','Ballari','Belagavi','Bengaluru Rural','Bengaluru Urban','Bidar','Chamarajanagar','Chikballapur','Chikkamagaluru','Chitradurga','Dakshina Kannada','Davanagere','Dharwad','Gadag', 'Hassan','Haveri','Kalaburagi','Kodagu','Kolar','Koppal','Mandya','Mysuru','Raichur','Ramanagara','Shivamogga','Tumakuru', 'Udupi','Uttara Kannada','Vijayapura','Yadgir','Vijayanagara'],
    'Kerala': ['Alappuzha','Ernakulam','Idukki','Kannur','Kasaragod','Kollam','Kottayam','Kozhikode','Malappuram','Palakkad','Pathanamthitta','Thiruvananthapuram','Thrissur','Wayanad'],
    'Madhya Pradesh':['Agar Malwa','Alirajpur','Anuppur','Ashoknagar','Balaghat','Barwani','Betul','Bhind','Bhopal','Burhanpur','Chhatarpur','Chhindwara','Damoh','Datia','Dewas','Dhar','Dindori','Guna','Gwalior','Harda','Hoshangabad','Indore','Jabalpur','Jhabua','Katni','Khandwa','Khargone','Mandla','Mandsaur','Morena','Narsinghpur','Neemuch','Niwari','Panna','Raisen','Rajgarh','Ratlam','Rewa','Sagar','Satna','Sehore','Seoni','Shahdol','Shajapur','Sheopur','Shivpuri','Sidhi','Singrauli','Tikamgarh','Ujjain','Umaria','Vidisha'],
    'Maharashtra': ['Ahmednagar','Akola','Amravati','Aurangabad','Beed','Bhandara','Buldhana','Chandrapur','Dhule','Gadchiroli','Gondia','Hingoli','Jalgaon','Jalna','Kolhapur','Latur','Mumbai City','Mumbai Suburban','Nagpur','Nanded','Nandurbar','Nashik','Osmanabad','Palghar','Parbhani','Pune','Raigad','Ratnagiri','Sangli','Satara','Sindhudurg','Solapur','Thane','Wardha','Washim','Yavatmal'],
    'Manipur':['Bishnupur','Chandel','Churachandpur','Imphal East','Imphal West', 'Jiribam','Kakching','Kamjong','Kangpokpi','Noney', 'Pherzawl', 'Senapati','Tamenglong','Tengnoupal','Thoubal','Ukhrul'],	
    'Meghalaya':['East Garo Hills','East Jaintia Hills','East Khasi Hills','North Garo Hills','Ri Bhoi','South Garo Hills','South West Garo Hills','South West Khasi Hills','West Garo Hills','West Jaintia Hills','West Khasi Hills','South West Khasi Hills'],
    'Mizoram':['Aizawl','Champhai','Kolasib', 'Lawngtlai','Lunglei', 'Mamit','Saiha','Serchhip','Hnahthial','Saitual','Khawzawl'],	
    'Nagaland':[ 'Dimapur','Kiphire','Kohima','Longleng','Mokokchung','Mon','Peren','Phek','Tuensang','Wokha', 'Zunheboto','Noklak'],	
    'Odisha':['Angul','Balangir','Balasore','Bargarh','Bhadrak','Boudh','Cuttack','Deogarh','Dhenkanal','Gajapati','Ganjam', 'Jagatsinghpur', 'Jajpur', 'Jharsuguda', 'Kalahandi','Kandhamal','Kendrapara', 'Kendujhar (Keonjhar)','Khordha','Koraput','Malkangiri', 'Mayurbhanj', 'Nabarangpur',  'Nayagarh', 'Nuapada', 'Puri','Rayagada', 'Sambalpur', 'Sonepur','Sundergarh'],	
    'Punjab':['Amritsar','Barnala', 'Bathinda','Faridkot', 'Fatehgarh Sahib', 'Fazilka', 'Ferozepur', 'Gurdaspur','Hoshiarpur',  'Jalandhar', 'Kapurthala', 'Ludhiana','Mansa','Moga','Muktsar','Nawanshahr (Shahid Bhagat Singh Nagar)','Pathankot','Patiala','Rupnagar','Sangrur','SAS Nagar (Mohali)','Tarn Taran'],	
    'Rajasthan':['Ajmer', 'Alwar', 'Banswara', 'Baran', 'Barmer', 'Bharatpur', 'Bhilwara', 'Bikaner', 'Bundi', 'Chittorgarh', 'Churu', 'Dausa', 'Dholpur','Dungarpur','Hanumangarh','Jaipur','Jaisalmer','Jalore','Jhalawar','Jhunjhunu','Jodhpur', 'Karauli','Kota','Nagaur','Pali','Pratapgarh','Rajsamand','Sawai Madhopur', 'Sikar','Sirohi','Tonk','Udaipur'],
    'Sikkim':['East Sikkim','North Sikkim','South Sikkim','West Sikkim'],	
    'Tamil Nadu':['Ariyalur','Chennai','Coimbatore', 'Cuddalore', 'Dharmapuri', 'Dindigul', 'Erode', 'Kanchipuram', 'Kanyakumari', 'Karur',  'Krishnagiri',  'Madurai', 'Nagapattinam', 'Namakkal', 'Perambalur', 'Pudukkottai','Ramanathapuram', 'Salem',  'Sivaganga',  'Tenkasi', 'Thanjavur','The Nilgiris', 'Theni',  'Thoothukudi (Tuticorin)', 'Tiruchirappalli', 'Tirunelveli','Tirupur','Tiruvallur', 'Tiruvannamalai','Tiruvarur','Vellore', 'Viluppuram','Virudhunagar'],	
    'Telangana':['Adilabad','Bhadradri Kothagudem','Hyderabad','Jagtial','Jangaon','Jayashankar Bhoopalpally','Jogulamba Gadwal','Kamareddy','Karimnagar','Khammam','Komaram Bheem Asifabad','Mahabubabad','Mahbubnagar','Mancherial','Medak', 'Medchal-Malkajgiri', 'Mulugu','Nagarkurnool', 'Nalgonda','Narayanpet', 'Nirmal', 'Nizamabad','Peddapalli','Rajanna Sircilla', 'Rangareddy','Sangareddy','Siddipet','Suryapet','Vikarabad','Wanaparthy','Warangal Rural','Warangal Urban','Yadadri Bhuvanagiri'],
    'Tripura':['Dhalai', 'Gomati','Khowai', 'North Tripura', 'Sepahijala', 'South Tripura','Unakoti','West Tripura'],	
    'Uttar Pradesh':[ 'Agra','Aligarh','Ambedkar Nagar','Amethi','Amroha','Auraiya','Ayodhya','Azamgarh','Baghpat','Bahraich','Ballia','Balrampur','Banda','Barabanki','Bareilly','Basti','Bhadohi','Bijnor','Budaun','Bulandshahr','Chandauli','Chitrakoot','Deoria','Etah','Etawah','Farrukhabad','Fatehpur','Firozabad','Gautam Buddha Nagar','Ghaziabad', 'Ghazipur', 'Gonda', 'Gorakhpur','Hamirpur','Hapur','Hardoi','Hathras','Jalaun','Jaunpur','Jhansi','Kannauj','Kanpur Dehat','Kanpur Nagar','Kasganj','Kaushambi','Kushinagar','Lakhimpur Kheri','Lalitpur','Lucknow','Maharajganj', 'Mahoba','Mainpuri','Mathura','Mau','Meerut','Mirzapur', 'Moradabad','Muzaffarnagar','Pilibhit','Pratapgarh','Raebareli', 'Rampur', 'Saharanpur', 'Sambhal','Sant Kabir Nagar','Shahjahanpur', 'Shamli', 'Shravasti','Siddharthnagar', 'Sitapur', 'Sonbhadra', 'Sultanpur', 'Unnao','Varanasi'],	
    'Uttarakhand':['Almora','Bageshwar','Chamoli','Champawat','Dehradun', 'Haridwar','Nainital','Pauri Garhwal', 'Pithoragarh','Rudraprayag','Tehri Garhwal','Udham Singh Nagar','Uttarkashi'],	
    'West Bengal':[ 'Alipurduar', 'Bankura', 'Birbhum','Cooch Behar','Dakshin Dinajpur', 'Darjeeling', 'Hooghly','Howrah','Jalpaiguri', 'Jhargram', 'Kalimpong', 'Kolkata', 'Malda', 'Murshidabad', 'Nadia', 'North 24 Parganas','Paschim Bardhaman','Paschim Medinipur','Purba Bardhaman','Purba Medinipur', 'Purulia',  'South 24 Parganas','Uttar Dinajpur'],
}

USER_TYPES = [
    'Taxpayer',
    'Tax Deductor',
    'Tax Collector (e-Commerce)',
    'GST Practitioner',
    'Non Resident Texable Person',
    'United Nation Body',
    'Consulate or Embassy of Foreign Country',
    'Other Notified Person',
    'Non-Resident Online Services Provider',
]

# Test credentials for validation
ALLOWED_TEST_CREDENTIALS = [
    {
        'user_type': 'Taxpayer',
        'state': 'Karnataka',
        'district': 'Bengaluru Rural',
        'business_name': 'Alwin Thomas',
        'pan_number': 'BCBXJ3012K',
        'email': 'alwint@nergymail.com',
        'mobile': '2363987456'
    },
    {
        'user_type': 'Taxpayer',
        'state': 'Karnataka',
        'district': 'Bengaluru Rural',
        'business_name': 'Shibin Agencies',
        'pan_number': 'AAAXJ2101K',
        'email': 'shibin@nergymail.com',
        'mobile': '2363987666'
    },
    {
        'user_type': 'Taxpayer',
        'state': 'Tamil Nadu',
        'district': 'Chennai',
        'business_name': 'Rohith Associates',
        'pan_number': 'CBBXR1330K',
        'email': 'rohith@nergymail.com',
        'mobile': '2396398745'
    },
    {
        'user_type': 'Taxpayer',
        'state': 'Uttar Pradesh',
        'district': 'Varanasi',
        'business_name': 'Akhil Agencies',
        'pan_number': 'BACXM3031K',
        'email': 'akhil@nergymail.com',
        'mobile': '2363987456'
    },
    {
        'user_type': 'Taxpayer',
        'state': 'Karnataka',
        'district': 'Bengaluru Urban',
        'business_name': 'Ashish Electricals',
        'pan_number': 'CBCXP1333K',
        'email': 'ashish@nergymail.com',
        'mobile': '2363987456'
    }
]


def validate_test_credentials(form_data):
    """
    Validate form data against allowed test credentials
    Returns (is_valid, error_message)
    """
    # Add debugging to see what we're getting
    print("DEBUG - Form data received:", form_data)
    print("DEBUG - ALLOWED_TEST_CREDENTIALS type:", type(ALLOWED_TEST_CREDENTIALS))
    print("DEBUG - ALLOWED_TEST_CREDENTIALS content:", ALLOWED_TEST_CREDENTIALS)
    
    # Ensure form_data is not None and has the expected structure
    if not form_data:
        return False, "No form data received"
    
    # Check if the submitted form data matches any of the allowed test credentials
    for i, allowed_credential in enumerate(ALLOWED_TEST_CREDENTIALS):
        print(f"DEBUG - Checking credential {i}: {allowed_credential}")
        
        # Check each field individually for debugging
        user_type_match = form_data.get('user_type') == allowed_credential.get('user_type')
        state_match = form_data.get('state') == allowed_credential.get('state')
        district_match = form_data.get('district') == allowed_credential.get('district')
        business_name_match = form_data.get('business_name') == allowed_credential.get('business_name')
        pan_match = form_data.get('pan_number') == allowed_credential.get('pan_number')
        email_match = form_data.get('email') == allowed_credential.get('email')
        mobile_match = form_data.get('mobile') == allowed_credential.get('mobile')
        
        print(f"DEBUG - Matches for credential {i}:")
        print(f"  User Type: {user_type_match} ({form_data.get('user_type')} vs {allowed_credential.get('user_type')})")
        print(f"  State: {state_match} ({form_data.get('state')} vs {allowed_credential.get('state')})")
        print(f"  District: {district_match} ({form_data.get('district')} vs {allowed_credential.get('district')})")
        print(f"  Business Name: {business_name_match} ({form_data.get('business_name')} vs {allowed_credential.get('business_name')})")
        print(f"  PAN: {pan_match} ({form_data.get('pan_number')} vs {allowed_credential.get('pan_number')})")
        print(f"  Email: {email_match} ({form_data.get('email')} vs {allowed_credential.get('email')})")
        print(f"  Mobile: {mobile_match} ({form_data.get('mobile')} vs {allowed_credential.get('mobile')})")
        
        if (user_type_match and state_match and district_match and 
            business_name_match and pan_match and email_match and mobile_match):
            print(f"DEBUG - Found matching credential at index {i}")
            return True, ""
    
    # If no match found, return error with valid credential examples
    error_message = "Registration Error: Only test credentials are allowed. Please use one of the following valid combinations:"
    
    for i, credential in enumerate(ALLOWED_TEST_CREDENTIALS):
        error_message += f"\n\n{i+1}. User Type: {credential.get('user_type', 'N/A')}"
        error_message += f"\n   State: {credential.get('state', 'N/A')}"
        error_message += f"\n   District: {credential.get('district', 'N/A')}"
        error_message += f"\n   Business Name: {credential.get('business_name', 'N/A')}"
        error_message += f"\n   PAN: {credential.get('pan_number', 'N/A')}"
        error_message += f"\n   Email: {credential.get('email', 'N/A')}"
        error_message += f"\n   Mobile: {credential.get('mobile', 'N/A')}"
    
    return False, error_message


def registration_step1(request):
    """Handle the first step of registration"""
    if request.method == 'POST':
        # Get form data
        form_data = {
            'user_type': request.POST.get('user_type'),
            'state': request.POST.get('state'),
            'district': request.POST.get('district'),
            'business_name': request.POST.get('business_name'),
            'pan_number': request.POST.get('pan_number'),
            'email': request.POST.get('email'),
            'mobile': request.POST.get('mobile'),
        }
        
        # Validate against test credentials
        is_valid, error_message = validate_test_credentials(form_data)
        
        if not is_valid:
            messages.error(request, error_message)
            context = {
                'states_districts': STATES_DISTRICTS,
                'user_types': USER_TYPES,
                'form_data': form_data,  # Preserve form data for user convenience
            }
            return render(request, 'step1.html', context)
        
        # Store form data in session if validation passes
        request.session['registration_data'] = form_data
        
        # Generate dummy OTPs (always 123456 for demo)
        request.session['mobile_otp'] = '123456'
        request.session['email_otp'] = '123456'
        
        return redirect('registration_step2')
    
    context = {
        'states_districts': STATES_DISTRICTS,
        'user_types': USER_TYPES,
    }
    return render(request, 'step1.html', context)

def registration_step2(request):
    """Handle OTP verification step"""
    if 'registration_data' not in request.session:
        messages.error(request, 'Session expired. Please start registration again.')
        return redirect('registration_step1')
    
    if request.method == 'POST':
        mobile_otp = request.POST.get('mobile_otp')
        email_otp = request.POST.get('email_otp')
        
        # Check if OTPs match the demo values
        if mobile_otp == request.session.get('mobile_otp') and email_otp == request.session.get('email_otp'):
            # Registration successful, clear session or store permanently
            registration_data = request.session.get('registration_data')
            messages.success(request, 'Registration successful! Welcome, {}'.format(registration_data.get('business_name')))
            
            # Optionally clear session data after successful registration
            request.session.pop('registration_data', None)
            request.session.pop('mobile_otp', None)
            request.session.pop('email_otp', None)
            
            return redirect('registration_success')  # This should be a named URL to a success page
        else:
            messages.error(request, 'Invalid OTPs. Please try again.')
    
    return render(request, 'step2.html')


@csrf_exempt
def get_districts(request):
    """AJAX endpoint to get districts based on selected state"""
    if request.method == 'POST':
        data = json.loads(request.body)
        state = data.get('state')
        districts = STATES_DISTRICTS.get(state, [])
        return JsonResponse({'districts': districts})
    return JsonResponse({'districts': []})

@csrf_exempt
def resend_otp(request):
    """AJAX endpoint to resend OTP"""
    if request.method == 'POST':
        data = json.loads(request.body)
        otp_type = data.get('type')  # 'mobile' or 'email'
        
        # Generate new dummy OTP (always 123456)
        new_otp = '123456'
        
        if otp_type == 'mobile':
            request.session['mobile_otp'] = new_otp
            return JsonResponse({'success': True, 'message': 'Mobile OTP resent successfully', 'otp': new_otp})
        elif otp_type == 'email':
            request.session['email_otp'] = new_otp
            return JsonResponse({'success': True, 'message': 'Email OTP resent successfully', 'otp': new_otp})
    
    return JsonResponse({'success': False, 'message': 'Failed to resend OTP'})

def registration_success(request):
    """Registration success page"""
    return render(request, 'registrationsuccesful.html')




# Hardcoded valid TRNs and CAPTCHA
VALID_TRNS = [
    "172200059541TRN",
    # "172200059542TRN",
    # "172200059543TRN",  # you can add more
]

CAPTCHA_CODE = "yekxp"

def trn_page(request):
    if request.method == "POST":
        trn = request.POST.get("trn", "").strip()
        captcha = request.POST.get("captcha", "").strip().lower()

        if trn in VALID_TRNS:
            if captcha == CAPTCHA_CODE:
                request.session['trn'] = trn  # Optional: store TRN in session
                return redirect('verify_otp')  # redirect to OTP page
            else:
                messages.error(request, "Invalid CAPTCHA. Please try again.")
        else:
            messages.error(request, "Invalid TRN. Please enter a valid Temporary Reference Number.")
            
    return render(request, 'trn_login.html')







def verify_otp(request):
    if request.method == "POST":
        otp = request.POST.get('otp')
        if otp == "123456":
            return redirect('otp_success')
        else:
            messages.error(request, "Invalid OTP. Please try again.")
    return render(request, 'verify_otp.html')

def otp_success(request):
    return render(request, 'otp_success.html')


def verify_otp(request):
    if request.method == 'POST':
        otp_entered = request.POST.get('otp')
        if otp_entered == '123456':
            messages.success(request, 'OTP verified successfully!')
            return redirect('gst_dashboard')  # Change 'dashboard' to your desired named URL
        else:
            messages.error(request, 'Invalid OTP. Please try again.')

    return render(request, 'verify_otp.html')  # your template filename


from datetime import datetime, timedelta

def gst_dashboard(request):
    creation_date = datetime.now().date()
    expiry_date = creation_date + timedelta(days=15)
    
    context = {
        'creation_date': creation_date.strftime("%d/%m/%Y"),
        'expiry_date': expiry_date.strftime("%d/%m/%Y"),
    }
    return render(request, 'gst_dashboard.html', context)




def registration_form(request):
    if request.method == 'POST':
        trade_name = request.POST.get('trade_name')
        constitution = request.POST.get('constitution')

        # Process the form data here (save to DB or print)
        print("Trade Name:", trade_name)
        print("Constitution:", constitution)

        return render(request, 'registration_form.html', {
            'last_modified': datetime.now().strftime('%d/%m/%Y'),
            'due_date': (datetime.now() + timedelta(days=15)).strftime('%d/%m/%Y'),
            'message': "Form submitted successfully!"
        })

    return render(request, 'registration_form.html', {
        'last_modified': datetime.now().strftime('%d/%m/%Y'),
        'due_date': (datetime.now() + timedelta(days=15)).strftime('%d/%m/%Y')
    })








from django.shortcuts import render, get_object_or_404
from .models import CourseTopic1, CourseContent1

def course_overview1(request):
    topics = list(CourseTopic1.objects.order_by('order'))
    selected_topic = topics[0] if topics else None
    content = CourseContent1.objects.filter(topic=selected_topic).first() if selected_topic else None

    previous_topic = None
    next_topic = None

    if selected_topic:
        current_index = topics.index(selected_topic)
        if current_index > 0:
            previous_topic = topics[current_index - 1]
        if current_index < len(topics) - 1:
            next_topic = topics[current_index + 1]

    return render(request, 'course_overview1.html', {
        'topics': topics,
        'selected_topic': selected_topic,
        'content': content,
        'previous_topic': previous_topic,
        'next_topic': next_topic,
    })


def course_topic_detail1(request, topic_id):
    topics = list(CourseTopic1.objects.order_by('order'))
    selected_topic = get_object_or_404(CourseTopic1, pk=topic_id)
    content = CourseContent1.objects.filter(topic=selected_topic).first()

    previous_topic = None
    next_topic = None

    if selected_topic in topics:
        current_index = topics.index(selected_topic)
        if current_index > 0:
            previous_topic = topics[current_index - 1]
        if current_index < len(topics) - 1:
            next_topic = topics[current_index + 1]

    return render(request, 'course_overview1.html', {
        'topics': topics,
        'selected_topic': selected_topic,
        'content': content,
        'previous_topic': previous_topic,
        'next_topic': next_topic,
    })


def gov1(request):
    topic_id = request.GET.get('topic_id')
    # Render or process task logic here if needed
    return render(request, 'gov1.html') 



def gov2(request):
    topic_id = request.GET.get('topic_id')
    # Render or process task logic here if needed
    return render(request, 'gov2.html') 



def NIL_Return_Filinglog(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        captcha = request.POST.get('captcha')

        # Hardcoded credentials
        correct_username = 'NERGYINDIA'
        correct_password = 'Nergy@123'
        correct_captcha = 'yekxp'

        # Validate input
        if username == correct_username and password == correct_password and captcha.lower() == correct_captcha.lower():
            return redirect('trn_dashboard')
        else:
            messages.error(request, 'Invalid login credentials or captcha.')

    return render(request, 'NIL_Return_Filinglog.html') 

def trn_dashboard(request):
    return render(request, 'trn_dashboard.html') 

def gst_ledger_dashboard(request):
    return render(request, 'gst_ledger_dashboard.html') 




def file_returns(request):
    return render(request, 'file_returns.html')


def gstr1_summary(request):
    fy = request.GET.get('fy', '')
    quarter = request.GET.get('quarter', '')
    period = request.GET.get('period', '')

    context = {
        'financial_year': fy,
        'quarter': quarter,
        'period': period,
    }
    return render(request, 'gstr1_summary.html', context)



def gst_outward_supplies(request):
    return render(request, 'gst-outward-supplies.html')


def file_gstr1(request):
    return render(request, 'gstr1_file.html')




def gstr3b_return(request):
    return render(request, 'gstr3b_return.html')

def gstr3b_filing(request):
    return render(request, 'gstr3b_filing.html')



from .models import CourseTopic2, CourseContent2

def course_overview2(request):
    topics = list(CourseTopic2.objects.order_by('order'))
    selected_topic = topics[0] if topics else None
    content = CourseContent2.objects.filter(topic=selected_topic).first() if selected_topic else None

    previous_topic = None
    next_topic = None

    if selected_topic:
        current_index = topics.index(selected_topic)
        if current_index > 0:
            previous_topic = topics[current_index - 1]
        if current_index < len(topics) - 1:
            next_topic = topics[current_index + 1]

    return render(request, 'course_overview2.html', {
        'topics': topics,
        'selected_topic': selected_topic,
        'content': content,
        'previous_topic': previous_topic,
        'next_topic': next_topic,
    })


def course_topic_detail2(request, topic_id):
    topics = list(CourseTopic2.objects.order_by('order'))
    selected_topic = get_object_or_404(CourseTopic2, pk=topic_id)
    content = CourseContent2.objects.filter(topic=selected_topic).first()

    previous_topic = None
    next_topic = None

    if selected_topic in topics:
        current_index = topics.index(selected_topic)
        if current_index > 0:
            previous_topic = topics[current_index - 1]
        if current_index < len(topics) - 1:
            next_topic = topics[current_index + 1]

    return render(request, 'course_overview2.html', {
        'topics': topics,
        'selected_topic': selected_topic,
        'content': content,
        'previous_topic': previous_topic,
        'next_topic': next_topic,
    })


def NIL_Return_Filinglog1(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        captcha = request.POST.get('captcha')

        print("Received:", username, password, captcha)  # Debug

        correct_username = 'KKR007'
        correct_password = 'Icom@123'
        correct_captcha = 'yekxp'

        if username == correct_username and password == correct_password and captcha.lower() == correct_captcha.lower():
            return redirect('trn_dashboard1')
        else:
            messages.error(request, 'Invalid login credentials or captcha.')

    return render(request, 'NIL_Return_Filinglog1.html')


def trn_dashboard1(request):
    return render(request, 'trn_dashboard1.html') 



def gst_ledger_dashboard1(request):
    return render(request, 'gst_ledger_dashboard1.html') 






def file_returns1(request):
    return render(request, 'file_returns1.html')



def registration_success1(request):
    """Registration success page"""
    return render(request, 'registrationsuccesful1.html')



def gstr1_summary1(request):
    fy = request.GET.get('fy', '')
    quarter = request.GET.get('quarter', '')
    period = request.GET.get('period', '')

    context = {
        'financial_year': fy,
        'quarter': quarter,
        'period': period,
    }
    return render(request, 'gstr1_summary1.html', context)


def gstr_b2b_invoices(request):
    return render(request, 'gstr_b2b_invoices.html')


def gstinvoiceform(request):
    return render(request, 'gstinvoiceform.html')


def invoice_listing(request):
    return render(request, 'invoice-listing.html')


def gstr_b2b_invoices1(request):
    return render(request, 'gstr_b2b_invoices1.html')



def b2cl_invoice_entry_view(request):
    return render(request, 'b2cl_invoice_entry.html')


def summary_page(request):
    return render(request, 'summary-page.html')




def gstr_3b(request):
    return render(request, 'gstr-3b.html')

def gstr3b_filing_porta1(request):
    return render(request, 'gstr3b_filing_portal.html')


def gst_payment_interface(request):
    return render(request, 'gst-payment-interface.html')




from django.contrib.auth import logout

def user_logout(request):
    logout(request)             # clears auth/session
    return redirect('log')      # redirects to login view




def page3b(request):
    return render(request, 'page3b.html')