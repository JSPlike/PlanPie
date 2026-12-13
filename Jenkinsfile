// EC2 dev 서버 배포 파이프라인
// 필요한 Jenkins Credentials: planpie-env (Secret file, deploy/.env 내용)
pipeline {
  agent any

  options {
    disableConcurrentBuilds()
    timeout(time: 30, unit: 'MINUTES')
    buildDiscarder(logRotator(numToKeepStr: '10'))
  }

  environment {
    COMPOSE_FILE = 'deploy/docker-compose.yml'
  }

  stages {
    stage('Prepare .env') {
      steps {
        withCredentials([file(credentialsId: 'planpie-env', variable: 'ENV_FILE')]) {
          sh 'cp "$ENV_FILE" deploy/.env'
        }
      }
    }

    stage('Build') {
      steps {
        sh 'docker compose build'
      }
    }

    stage('Deploy') {
      steps {
        sh 'docker compose up -d --remove-orphans'
      }
    }

    stage('Health check') {
      steps {
        // backend가 마이그레이션을 마치고 뜰 때까지 최대 2분 대기
        sh '''
          for i in $(seq 1 24); do
            if docker compose exec -T nginx wget -q -O /dev/null http://127.0.0.1/admin/login/; then
              echo "OK"; exit 0
            fi
            sleep 5
          done
          docker compose logs --tail=50 backend
          exit 1
        '''
      }
    }
  }

  post {
    always {
      sh 'rm -f deploy/.env'
      sh 'docker image prune -f'
    }
  }
}
