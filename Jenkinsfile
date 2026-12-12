// Pipeline CI/CD aplikasi Info Alamat IPv4/IPv6 Kelompok 9.
// Polanya mengikuti praktikum CI/CD dengan GitHub dan Jenkins:
// kode diambil dari GitHub, dependensi dipasang, pengujian otomatis
// dijalankan, lalu aplikasi diperiksa siap dijalankan. Kalau ada
// tahap yang gagal, pipeline berhenti dan hasilnya dinyatakan gagal.

pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                // Mengambil kode terbaru dari repository GitHub.
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh 'pip3 install -r requirements.txt'
            }
        }

        stage('Test') {
            steps {
                // Menjalankan seluruh pengujian otomatis.
                sh 'python3 -m unittest test_ip_info -v'
            }
        }

        stage('Build Check') {
            steps {
                // Memastikan kode aplikasi tidak ada kesalahan sintaks
                // dan siap dijalankan.
                sh 'python3 -m py_compile ip_info.py'
                sh 'python3 ip_info.py --help'
            }
        }
    }

    post {
        success {
            echo 'Pipeline selesai: pengujian lulus, aplikasi siap digunakan.'
        }
        failure {
            echo 'Pipeline gagal: periksa log tahap yang bermasalah.'
        }
    }
}
