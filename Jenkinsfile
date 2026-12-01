pipeline {
    agent any

    environment {
        IMAGE     = 'evaluacion3-app'
        CONTAINER = 'evaluacion3-app'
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

        stage('Despliegue') {
            steps {
                sh '''
                    docker rm -f $CONTAINER || true
                    docker run -d --name $CONTAINER -p 8081:5000 $IMAGE:$BUILD_NUMBER
                    sleep 3
                    docker exec $CONTAINER python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"
                '''
            }
        }
    }

    post {
        success { echo 'Pipeline finalizado con éxito. App en http://localhost:8081' }
        failure { echo 'El pipeline falló' }
    }
}
