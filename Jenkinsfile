// Runs on every commit (SCM webhook) and can be started by hand with a chosen suite.
pipeline {
    agent any

    triggers { githubPush() }

    parameters {
        choice(name: 'SUITE', choices: ['smoke', 'api', 'ui', 'e2e'], description: 'pytest marker to run')
        booleanParam(name: 'STORE_RESULTS', defaultValue: false, description: 'Save results to MySQL')
    }

    environment {
        DB_ENABLED = "${params.STORE_RESULTS}"
    }

    stages {
        stage('Checkout') { steps { checkout scm } }
        stage('Install') {
            steps {
                sh 'python3 -m venv venv'
                sh '. venv/bin/activate && pip install -r requirements.txt'
            }
        }
        stage('Test') {
            steps { sh '. venv/bin/activate && pytest -m ${SUITE} --headless' }
        }
    }

    post {
        always {
            allure includeProperties: false, results: [[path: 'reports/allure-results']]
            archiveArtifacts artifacts: 'reports/**, logs/**', allowEmptyArchive: true
        }
    }
}
