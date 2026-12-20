pipeline {
    agent any

    parameters {
        choice(name: 'SUITE', choices: ['test', 'ui', 'api', 'smoke', 'regression'], description: 'Набор тестов')
        choice(name: 'BROWSER', choices: ['chromium', 'firefox', 'webkit'], description: 'Браузер')
        booleanParam(name: 'HEADLESS', defaultValue: true, description: 'Запуск без окна браузера')
        string(name: 'BASE_URL', defaultValue: 'http://82.142.167.37:4881', description: 'Адрес веб-интерфейса')
        string(name: 'API_URL', defaultValue: 'http://82.142.167.37:4879', description: 'Адрес REST API')
    }

    environment {
        DB_HOST = '82.142.167.37'
        DB_PORT = '4832'
        DB_NAME = 'pflb_trainingcenter'
    }

    stages {
        stage('Install') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    make install
                '''
            }
        }

        stage('Test') {
            steps {
                withCredentials([
                    usernamePassword(credentialsId: 'pflb-web-user', usernameVariable: 'USER_LOGIN', passwordVariable: 'USER_PASSWORD'),
                    usernamePassword(credentialsId: 'pflb-db-read', usernameVariable: 'DB_USER', passwordVariable: 'DB_PASSWORD')
                ]) {
                    sh '''
                        . venv/bin/activate
                        make ${SUITE}
                    '''
                }
            }
        }
    }

    post {
        always {
            allure includeProperties: false, results: [[path: 'allure-results']]
            archiveArtifacts artifacts: 'test-results/**', allowEmptyArchive: true
        }
    }
}
