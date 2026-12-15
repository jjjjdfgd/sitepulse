pipeline {
    agent any

    environment {
        PYTHONUNBUFFERED = '1'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh 'python3 -m pip install --upgrade pip'
                sh 'pip install -r requirements.txt'
            }
        }

        stage('Syntax & Lint Check') {
            steps {
                sh 'python3 -m compileall -q sitepulse app.py cli.py tests'
                sh 'flake8 sitepulse app.py cli.py tests --max-line-length=100'
            }
        }

        stage('Unit & Integration Tests') {
            steps {
                sh 'pytest -v --junitxml=test-results.xml'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'test-results.xml'
        }
        success {
            echo 'SitePulse CI/CD Pipeline PASSED: Ready for deployment.'
        }
        failure {
            echo 'SitePulse CI/CD Pipeline FAILED: Check lint or pytest logs.'
        }
    }
}
