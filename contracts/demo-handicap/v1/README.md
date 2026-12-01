# Demonstration handicap role v1

Role: org.jns.concord.demo.handicap.v1. This is a test contract, not an official racing rule implementation.

Input and output use JSON and the adjacent schemas. JSON integer values are mathematical integers, including equivalent numeric representations such as 1.0. Corrected seconds = elapsed_seconds * 1000 / rating, rounded to nearest integer with ties upward. Reject invalid input without producing a successful result. Ignore unknown optional properties. No side effects. Transport and error envelope remain separate draft decisions.

A provider must pass the shared fixtures. Consumers must not depend on provider identity or implementation language.
