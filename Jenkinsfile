
pipeline {

    agent any

    options {
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '5'))
    }

    environment {
        AWS_REGION = 'ap-south-1'
        AWS_DEFAULT_REGION = 'ap-south-1'
        REPO = 'auditpilot'
        AUDITPILOT_MODEL = 'gemini-3.1-flash-lite'
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm

                script {
                    env.ACCOUNT_ID = sh(
                        script: 'aws sts get-caller-identity --query Account --output text',
                        returnStdout: true
                    ).trim()

                    env.REGISTRY = "${env.ACCOUNT_ID}.dkr.ecr.${env.AWS_REGION}.amazonaws.com"

                    env.IMAGE = "${env.REGISTRY}/${env.REPO}"
                }

                sh 'git log -1 --oneline'
            }
        }

        stage('Build image') {
            steps {
                sh '''
                    docker build \
                      -t "$IMAGE:$BUILD_NUMBER" .
                '''
            }
        }

        stage('Run tests') {
            steps {
                sh '''
                    docker build \
                      -f Dockerfile.test \
                      --build-arg BASE_IMAGE="$IMAGE:$BUILD_NUMBER" \
                      -t auditpilot-test:"$BUILD_NUMBER" .

                    docker run --rm \
                      --network none \
                      -v "$WORKSPACE:/src:ro" \
                      auditpilot-test:"$BUILD_NUMBER" \
                      sh -ec '
                        mkdir -p /tmp/testrepo
                        cp -R /src/. /tmp/testrepo/
                        cd /tmp/testrepo

                        git config --global --add safe.directory /tmp/testrepo

                        python scripts/make_data.py
                        python -m pytest tests/ -q
                      '

                    docker run --rm \
                      --network none \
                      "$IMAGE:$BUILD_NUMBER" \
                      python -m auditpilot.cli run --diagnostic
                '''
            }
        }

        stage('Push to ECR') {
            steps {
                sh '''
                    aws ecr get-login-password \
                      --region "$AWS_REGION" |
                    docker login \
                      --username AWS \
                      --password-stdin "$REGISTRY"

                    docker push "$IMAGE:$BUILD_NUMBER"

                    docker tag \
                      "$IMAGE:$BUILD_NUMBER" \
                      "$IMAGE:latest"

                    docker push "$IMAGE:latest"

                    docker logout "$REGISTRY"
                '''
            }
        }

        stage('Deploy') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'gemini_api_key',
                        variable: 'GOOGLE_API_KEY'
                    )
                ]) {
                    sh '''
                        set +x

                        docker rm -f auditpilot || true

                        docker volume create auditpilot-reports

                        docker run -d \
                          --name auditpilot \
                          --restart unless-stopped \
                          --security-opt no-new-privileges \
                          --cap-drop ALL \
                          -p 80:8000 \
                          -e GOOGLE_API_KEY \
                          -e GOOGLE_GENAI_USE_VERTEXAI=FALSE \
                          -e AUDITPILOT_MODEL \
                          -e AUDITPILOT_DIAGNOSTIC=0 \
                          -v auditpilot-reports:/app/docs \
                          "$IMAGE:$BUILD_NUMBER" \
                          adk web \
                          --host 0.0.0.0 \
                          --port 8000 \
                          /app
                    '''
                }

                sh '''
                    curl -fsSL \
                      --retry 15 \
                      --retry-connrefused \
                      --retry-delay 3 \
                      --max-time 15 \
                      http://127.0.0.1/dev-ui/ \
                      -o /dev/null

                    echo "Application health check passed"

                    docker ps --filter name=auditpilot
                '''
            }
        }
    }

    post {

        success {
            echo 'AuditPilot deployed successfully!'
        }

        failure {
            echo 'Pipeline failed. Check Console Output.'
        }

        always {
            sh '''
                docker image rm \
                  auditpilot-test:"$BUILD_NUMBER" || true
            '''
        }
    }
}
