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

    stage('Setup Python') {
      steps {
        sh 'python3 -m venv .venv'
        sh '. .venv/bin/activate && pip install --upgrade pip'
        sh '. .venv/bin/activate && pip install -r requirements.txt'
      }
    }

    stage('Static Check') {
      steps {
        sh '. .venv/bin/activate && python -m compileall src'
      }
    }

    stage('Docker Build') {
      steps {
        sh 'docker build -t ews-log-monitoring:latest .'
      }
    }
  }

  post {
    always {
      archiveArtifacts artifacts: '**/arsitektur-app.txt', allowEmptyArchive: true
    }
  }
}
