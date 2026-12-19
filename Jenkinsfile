pipeline {

    agent {
        label 'macos && android && appium && local'
    }
    parameters {

    choice(
        name: 'EXECUTION_MODE',
        choices: ['static', 'automation', 'ai_diagnostic', 'multi_app'],
        description: 'Select framework validation or mobile automation'
    )

    string(
        name: 'APPLICATION',
        defaultValue: 'cashify',
        trim: true,
        description: 'Registered application test suite'
    )

    text(name: 'MULTI_APP_MANIFEST', defaultValue: '[]', description: 'JSON jobs; no credentials')

    choice(
        name: 'ENVIRONMENT',
        choices: ['qa', 'staging'],
        description: 'Select application environment'
    )

    choice(
        name: 'TEST_SUITE',
        choices: [
            'smoke',
            'sanity',
            'regression',
            'functional',
            'e2e',
            'positive',
            'negative',
            'home',
            'sell',
            'buy',
            'repair',
            'search',
            'location',
            'validation',
            'framework',
            'all'
        ],
        description: 'Select test suite'
    )

    choice(
        name: 'EXECUTION_PROVIDER',
        choices: ['local', 'lambdatest'],
        description: 'Select local or cloud execution'
    )

    choice(
        name: 'DEVICE_TYPE',
        choices: ['physical', 'emulator', 'auto'],
        description: 'Select local device type'
    )

    choice(
        name: 'DEVICE_SELECTION',
        choices: ['manual', 'auto'],
        description: 'Select device allocation strategy'
    )

    string(
        name: 'DEVICE_IDS',
        defaultValue: '',
        trim: true,
        description: 'Comma-separated local Android device IDs'
    )

    string(name: 'LT_DEVICE_NAME', defaultValue: 'Pixel 10', trim: true)
    string(name: 'LT_PLATFORM_VERSION', defaultValue: '16', trim: true)
    string(name: 'LT_APP_ID', defaultValue: '', trim: true)
    string(name: 'LT_MAX_WORKERS', defaultValue: '1', trim: true,
           description: 'Confirmed account concurrency allowance')

    booleanParam(
        name: 'PARALLEL_ENABLED',
        defaultValue: false,
        description: 'Enable parallel execution'
    )

    string(
        name: 'WORKER_COUNT',
        defaultValue: '1',
        trim: true,
        description: 'Number of parallel workers'
    )

    booleanParam(
        name: 'RETRY_ENABLED',
        defaultValue: false,
        description: 'Enable controlled test retries'
    )

    booleanParam(
        name: 'RECORDING_ENABLED',
        defaultValue: true,
        description: 'Enable screen recording'
    )

    booleanParam(name: 'EMAIL_NOTIFICATIONS', defaultValue: false,
                 description: 'Send build status email to approved recipients')
    string(name: 'EMAIL_RECIPIENTS', defaultValue: '', trim: true,
           description: 'Comma-separated email addresses; required when notifications enabled')

    booleanParam(name: 'ARCHIVE_EVIDENCE', defaultValue: false,
                 description: 'Opt in to archiving potentially sensitive runtime evidence')

    booleanParam(
        name: 'AI_ENABLED',
        defaultValue: false,
        description: 'Enable optional Claude failure analysis'
    )
}

    // Optional cron and SCM polling: configure in the Jenkins job after approval.
    // Scheduled builds use static defaults; no automatic business execution.
    // Runtime is opt-in and initially local sequential only.
    options {

        timestamps()

        disableConcurrentBuilds()

        skipDefaultCheckout(true)

        timeout(time: 30, unit: 'MINUTES')

        buildDiscarder(
            logRotator(
                numToKeepStr: '20',
                artifactNumToKeepStr: '10'
            )
        )
    }

    environment {

        FRAMEWORK_NAME = 'AppiumFW'

        PYTHON_BASE = '/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14'

        PYTHONUNBUFFERED = '1'

        PIP_DISABLE_PIP_VERSION_CHECK = '1'

        ANDROID_HOME = "${env.HOME}/Library/Android/sdk"

        ANDROID_SDK_ROOT = "${env.HOME}/Library/Android/sdk"

        JAVA_HOME = '/opt/homebrew/opt/openjdk/libexec/openjdk.jdk/Contents/Home'

        PATH = "${env.WORKSPACE}/.venv/bin:/usr/local/bin:/opt/homebrew/bin:${JAVA_HOME}/bin:${ANDROID_HOME}/platform-tools:${ANDROID_HOME}/emulator:${env.PATH}"

        APPIUM_HOST = '127.0.0.1'

        APPIUM_PORT = '4723'

        APPIUM_STARTUP_TIMEOUT = '60'

    }

    stages {

        stage('Clean Workspace') {
            steps {
                deleteDir()
            }
        }

        stage('Pipeline Initialization') {

            steps {

                echo '========================================'

                echo "Framework: ${env.FRAMEWORK_NAME}"

                echo "Build Number: ${env.BUILD_NUMBER}"

                echo "Job Name: ${env.JOB_NAME}"

                echo "Execution Node: ${env.NODE_NAME}"

                echo "Workspace: ${env.WORKSPACE}"

                echo "Execution Mode: ${params.EXECUTION_MODE}"

echo "Environment: ${params.ENVIRONMENT}"
echo "Test Suite: ${params.TEST_SUITE}"
echo "Execution Provider: ${params.EXECUTION_PROVIDER}"
echo "Device Type: ${params.DEVICE_TYPE}"
echo "Device Selection: ${params.DEVICE_SELECTION}"
echo "Parallel Enabled: ${params.PARALLEL_ENABLED}"
echo "Worker Count: ${params.WORKER_COUNT}"
echo "Retry Enabled: ${params.RETRY_ENABLED}"
echo "Recording Enabled: ${params.RECORDING_ENABLED}"
echo "AI Enabled: ${params.AI_ENABLED}"

                echo '========================================'
            }
        }

        stage('Validate Build Parameters') {

    steps {

        script {

            if (params.EXECUTION_MODE == 'automation') {
                if (params.EXECUTION_PROVIDER != 'local') {
                    error('Runtime currently supports local execution only.')
                }
                if (params.DEVICE_SELECTION == 'manual' && !params.DEVICE_IDS?.trim()) {
                    error('Manual selection requires explicit device IDs.')
                }
                if (params.DEVICE_SELECTION == 'auto' && params.DEVICE_IDS?.trim()) {
                    error('Automatic selection requires empty DEVICE_IDS.')
                }
            }

            if (!(params.WORKER_COUNT ==~ /[1-9][0-9]*/)) {
                error('WORKER_COUNT must be a positive integer.')
            }

            if (!params.PARALLEL_ENABLED &&
                params.WORKER_COUNT != '1') {
                error(
                    'Sequential execution requires WORKER_COUNT=1.'
                )
            }

            if (params.EXECUTION_PROVIDER == 'lambdatest') {
                if (params.DEVICE_IDS?.trim()) {
                    error('Cloud execution does not accept local device IDs.')
                }
                if (!(params.LT_MAX_WORKERS ==~ /[1-9][0-9]*/) ||
                    params.WORKER_COUNT.toInteger() > params.LT_MAX_WORKERS.toInteger()) {
                    error('Worker count exceeds configured cloud allowance.')
                }
            }

            if (params.EMAIL_NOTIFICATIONS && !validRecipients(params.EMAIL_RECIPIENTS)) {
                error('Provide valid comma-separated email recipients.')
            }

            if (params.AI_ENABLED && params.EXECUTION_MODE == 'static') {
                error('AI is not available in static mode.')
            }
            if (params.EXECUTION_MODE == 'ai_diagnostic' && (!params.AI_ENABLED || params.EXECUTION_PROVIDER != 'local' || params.PARALLEL_ENABLED)) {
                error('AI diagnostic requires AI_ENABLED, local provider and sequential mode.')
            }

            echo 'Build parameter validation passed.'
        }
    }
}

        stage('Checkout Source Code') {

            steps {

                // Workspace was cleaned before parameter validation.
                checkout scm

                sh '''
                    git log -1 --oneline
                    git status --short
                '''
            }
        }

        stage('Validate Execution Environment') {

            steps {

                sh '''
                    set -eu

                    echo "Operating System:"
                    uname -a

                    echo "Python:"
                    "$PYTHON_BASE" --version

                    echo "Git:"
                    git --version

                    if [ "$EXECUTION_PROVIDER" = local ] && [ "$EXECUTION_MODE" != ai_diagnostic ]; then
                    echo "Node.js:"
                    node --version

                    echo "NPM:"
                    npm --version

                    echo "Java:"
                    java -version

                    echo "Appium:"
                    appium --version

                    echo "ADB:"
                    adb version

                    echo "Android SDK:"
                    test -d "$ANDROID_HOME"

                    fi
                    echo "Environment validation passed."
                '''
            }
        }

        stage('Setup Python Environment') {

            steps {

                sh '''
                    set -eu

                    "$PYTHON_BASE" -m venv .venv

                    .venv/bin/python --version

                    .venv/bin/python -m pip install \
                        -r requirements-lock.txt

                    if [ "$AI_ENABLED" = true ]; then
                        .venv/bin/python -m pip install anthropic
                    fi
                    .venv/bin/python -m pip check

                    echo "Python environment setup completed."
                '''
            }
        }

        stage('Static Code Validation') {

            steps {

                sh '''
                    set -eu

                    echo "Running Ruff lint checks..."

                    .venv/bin/ruff check .

                    echo "Running formatting validation..."

                    .venv/bin/ruff format --check .

                    echo "Running Python compilation..."

                    .venv/bin/python -m compileall -q \
                        config \
                        driver \
                        pages \
                        components \
                        tests \
                        utils \
                        ai \
                        defect_tracking \
                        diagnostics \
                        conftest.py

                    echo "Validating shell scripts..."

                    for script in scripts/*.sh; do

                        echo "Validating: $script"

                        bash -n "$script"

                    done

                    echo "All static validations passed."
                '''
            }
        }
        stage('Claude AI Diagnostic') {
            when { expression { params.EXECUTION_MODE == 'ai_diagnostic' } }
            steps {
                withCredentials([string(credentialsId: 'appiumfw-anthropic-api-key', variable: 'ANTHROPIC_API_KEY')]) {
                    sh 'set +x; AI_PROVIDER=claude .venv/bin/python -m ai.ci_diagnostic'
                }
            }
        }
        stage('Prepare Automation Execution') {
            when { expression { params.EXECUTION_MODE in ['static', 'automation'] } }

            steps {

                script {
                    if (params.EXECUTION_PROVIDER == 'lambdatest') {
                        withCredentials([usernamePassword(
                            credentialsId: 'appiumfw-lambdatest-credentials',
                            usernameVariable: 'LT_USERNAME',
                            passwordVariable: 'LT_ACCESS_KEY'
                        )]) {
                            sh '''
                                set +x
                                set -eu
                                .venv/bin/python -c 'from utils.cloud_config_manager import CloudConfigManager; CloudConfigManager.validate_configuration(); print("Cloud configuration validated")'
                                bash scripts/run_tests.sh
                            '''
                        }
                    } else if (params.AI_ENABLED) {
                        withCredentials([string(credentialsId: 'appiumfw-anthropic-api-key', variable: 'ANTHROPIC_API_KEY')]) {
                            sh 'set +x; AI_PROVIDER=claude bash scripts/run_tests.sh'
                        }
                    } else {
                        sh 'bash scripts/run_tests.sh'
                    }
                }
            }
        }
        stage('Multi-application execution') {
            when { expression { params.EXECUTION_MODE == 'multi_app' } }
            steps {
                writeFile file: 'multi-app-manifest.json', text: params.MULTI_APP_MANIFEST
                script {
                    def providers = sh(script: '.venv/bin/python scripts/run_multi_app.py multi-app-manifest.json --providers-only', returnStdout: true).trim().readLines()
                    def command = 'set +x; mkdir -p artifacts/ci; touch artifacts/ci/runtime-started; .venv/bin/python scripts/run_multi_app.py multi-app-manifest.json --cloud-limit "$LT_MAX_WORKERS"'
                    if (providers.contains('lambdatest')) {
                        withCredentials([usernamePassword(credentialsId: 'appiumfw-lambdatest-credentials', usernameVariable: 'LT_USERNAME', passwordVariable: 'LT_ACCESS_KEY')]) {
                            sh command
                        }
                    } else {
                        sh command
                    }
                }
            }
        }
        stage('Framework Validation Summary') {
            when { expression { params.EXECUTION_MODE == 'static' } }

            steps {

                sh '''
                    set -eu
                    mkdir -p artifacts/ci
                    printf '%s\n' "Build: $BUILD_NUMBER" "Provider: $EXECUTION_PROVIDER" "Mode: static" "Static checks: passed" "Business tests: not executed" > artifacts/ci/static-summary.txt
                '''
                echo 'Framework infrastructure validation completed.'

                echo 'Business test execution is currently disabled.'

                echo 'Live runtime validation is separate from static checks.'
            }
        }
    }

    post {

        always {

            echo "Pipeline execution completed."

            echo "Build URL: ${env.BUILD_URL}"

            script {
                if (currentBuild.currentResult == 'SUCCESS' && fileExists('artifacts/ci/static-summary.txt')) {
                    archiveArtifacts artifacts: 'artifacts/ci/static-summary.txt', fingerprint: true
                }
                if (params.EXECUTION_MODE == 'ai_diagnostic') {
                    archiveArtifacts artifacts: 'artifacts/ci/ai-diagnostic/status.json', allowEmptyArchive: true
                    if (params.ARCHIVE_EVIDENCE) {
                        archiveArtifacts artifacts: 'artifacts/ci/ai-diagnostic/ai/**', allowEmptyArchive: true
                    }
                }
                // Runtime publishers deliberately remain gated until execution is enabled.
                if (params.EXECUTION_MODE in ['automation', 'multi_app'] && fileExists('artifacts/ci/runtime-started')) {
                    sh '.venv/bin/python scripts/build_dashboard.py'
                    if (params.ARCHIVE_EVIDENCE) {
                        archiveArtifacts artifacts: 'artifacts/dashboard/index.html', allowEmptyArchive: true
                    }
                    archiveArtifacts artifacts: 'artifacts/ci/pytest-exit-code.txt', allowEmptyArchive: true
                    if (params.ARCHIVE_EVIDENCE) {
                        junit testResults: 'reports/*/junit/**/*.xml', allowEmptyResults: true
                    }
                    if (params.ARCHIVE_EVIDENCE) {
                    archiveArtifacts artifacts: 'reports/defect_tracking/**/*.xlsx,reports/*/defect_tracking/**/*.xlsx,reports/ai_drafts/**/*.json,reports/*/ai_drafts/**/*.json,reports/*/ai/**,reports/*/html/**/*.html,reports/*/excel/**/*.xlsx,reports/*/json/**/*.json,reports/*/junit/**/*.xml,reports/*/allure-results/**,reports/*/allure-report/**', allowEmptyArchive: true
                    // Run-scoped reports are archived recursively above. Publish Allure from actual run directories.
                    def allurePaths = sh(script: "find reports -type d -path '*/allure-results/*' -prune 2>/dev/null || true", returnStdout: true).trim()
                    if (allurePaths) {
                        allure results: allurePaths.readLines().collect { [path: it] }, reportBuildPolicy: 'ALWAYS'
                    }
                        archiveArtifacts artifacts: 'screenshots/**/*.png,recordings/**/*.mp4,reports/*/page_sources/**/*.xml,logs/**/*.log', allowEmptyArchive: true
                    }
                }
            }
        }

        success {

            echo 'SUCCESS: Framework validation passed.'
        }

        failure {

            echo 'FAILURE: Framework validation failed.'

            echo 'Review the Jenkins console output.'
        }

        aborted {

            echo 'WARNING: Pipeline execution was aborted.'
        }

        cleanup {
            script {
                if (params.EMAIL_NOTIFICATIONS && validRecipients(params.EMAIL_RECIPIENTS)) {
                    def status = currentBuild.currentResult
                    def previous = currentBuild.previousBuild?.result
                    def label = status == 'SUCCESS' && (previous in ['FAILURE', 'UNSTABLE']) ? 'RECOVERED' : status
                    try {
                        emailext(
                            to: params.EMAIL_RECIPIENTS,
                            subject: "[${label}] AppiumFW - Build #${env.BUILD_NUMBER}",
                            mimeType: 'text/plain',
                            body: "Status: ${status}\nJob: ${env.JOB_NAME}\nBuild: ${env.BUILD_NUMBER}\nMode: ${params.EXECUTION_MODE}\nProvider: ${params.EXECUTION_PROVIDER}\nEnvironment: ${params.ENVIRONMENT}\nSuite: ${params.TEST_SUITE}\nBuild URL: ${env.BUILD_URL}\n"
                        )
                    } catch (Exception ignored) {
                        echo 'Email notification failed; check Jenkins email configuration.'
                    }
                }
            }
        }
    }
}

// Restrict input to simple comma-separated addresses; no headers or recipient macros.
def validRecipients(String value) {
    if (!value || value.length() > 1000) {
        return false
    }
    return value ==~ /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}( *, *[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})*/
}
