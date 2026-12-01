pipeline {
    agent any

    environment {
        IMAGE     = 'evaluacion3-app'
        CONTAINER = 'evaluacion3-app'
        NETWORK   = 'evaluacion3-net'
        ZAP_IMAGE = 'ghcr.io/zaproxy/zaproxy:stable'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Construcción') {
            steps {
                dir('Inicio') {
                    sh 'docker build -t $IMAGE:$BUILD_NUMBER -t $IMAGE:latest .'
                }
            }
        }

        stage('Pruebas') {
            steps {
                sh 'docker run --rm $IMAGE:$BUILD_NUMBER pytest -v'
            }
        }

        stage('Seguridad - SAST (Bandit)') {
            steps {
                sh '''
                    docker run --rm $IMAGE:$BUILD_NUMBER sh -c \
                      "pip install -q bandit && bandit -r /app -x /app/test_app.py -ll" > bandit-report.txt
                '''
            }
            post { always { archiveArtifacts artifacts: 'bandit-report.txt', allowEmptyArchive: true } }
        }

        stage('Seguridad - Dependencias (pip-audit)') {
            steps {
                sh '''
                    docker run --rm $IMAGE:$BUILD_NUMBER sh -c \
                      "pip install -q pip-audit && pip-audit -r /app/requirements.txt" > pipaudit-report.txt
                '''
            }
            post { always { archiveArtifacts artifacts: 'pipaudit-report.txt', allowEmptyArchive: true } }
        }

        stage('Seguridad - Imagen (Trivy)') {
            steps {
                sh '''
                    docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:latest \
                      image --severity CRITICAL --exit-code 1 --no-progress $IMAGE:$BUILD_NUMBER > trivy-report.txt
                '''
            }
            post { always { archiveArtifacts artifacts: 'trivy-report.txt', allowEmptyArchive: true } }
        }

        stage('Despliegue') {
            steps {
                sh '''
                    docker network create $NETWORK || true
                    docker rm -f $CONTAINER || true
                    docker run -d --name $CONTAINER --network $NETWORK -p 8081:5000 $IMAGE:$BUILD_NUMBER
                    sleep 3
                    docker exec $CONTAINER python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"
                '''
            }
        }

        stage('Seguridad - OWASP ZAP (DAST)') {
            steps {
                sh '''
                    docker rm -f zap-scan || true
                    docker pull $ZAP_IMAGE
                    docker run --name zap-scan --network $NETWORK $ZAP_IMAGE \
                        sh -c "mkdir -p /zap/wrk && zap-baseline.py -t http://$CONTAINER:5000 -r zap-report.html -I" || true
                    docker cp zap-scan:/zap/wrk/zap-report.html zap-report.html
                    docker rm -f zap-scan
                '''
            }
            post { always { archiveArtifacts artifacts: 'zap-report.html', allowEmptyArchive: true } }
        }
    }

    post {
        success { echo 'Pipeline OK. App en http://localhost:8081' }
        failure { echo 'El pipeline falló: revisa los reportes archivados' }
    }
}
