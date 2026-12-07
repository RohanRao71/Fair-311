plugins {
    java
    application
    jacoco
}

group = "com.fair311"
version = "0.1.0"

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }
}

repositories {
    mavenCentral()
}

val kafkaVersion = "4.1.0"
val jacksonVersion = "2.18.2"

dependencies {
    implementation("org.apache.kafka:kafka-streams:$kafkaVersion")
    implementation("org.apache.kafka:kafka-clients:$kafkaVersion")
    implementation("com.fasterxml.jackson.core:jackson-databind:$jacksonVersion")
    implementation("com.fasterxml.jackson.datatype:jackson-datatype-jsr310:$jacksonVersion")
    implementation("org.slf4j:slf4j-simple:2.0.16")

    testImplementation("org.apache.kafka:kafka-streams-test-utils:$kafkaVersion")
    testImplementation("com.networknt:json-schema-validator:1.5.6")
    testImplementation(platform("org.junit:junit-bom:5.11.4"))
    testImplementation("org.junit.jupiter:junit-jupiter")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

application {
    mainClass = "com.fair311.Main"
}

tasks.test {
    useJUnitPlatform()
    // shared JSON Schemas (also validated by the Python tests)
    systemProperty("fair311.schemas", layout.projectDirectory.dir("../schemas").asFile.absolutePath)
    testLogging {
        events("passed", "failed", "skipped")
    }
    finalizedBy(tasks.jacocoTestReport)
}

tasks.jacocoTestReport {
    dependsOn(tasks.test)
    reports {
        xml.required = true
        html.required = true
    }
}

tasks.withType<JavaCompile>().configureEach {
    options.compilerArgs.addAll(listOf("-Xlint:all", "-Xlint:-serial"))
}

// Prints the Java 21 toolchain home so scripts can launch the installed app with it
// (the system JDK may be older): JAVA_HOME=$(./gradlew -q printJavaHome)
tasks.register("printJavaHome") {
    val launcher = javaToolchains.launcherFor { languageVersion = JavaLanguageVersion.of(21) }
    doLast { println(launcher.get().metadata.installationPath.asFile.absolutePath) }
}
