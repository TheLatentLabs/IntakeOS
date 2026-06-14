import http from "k6/http";
import { check, sleep } from "k6";

const BASE_URL = __ENV.BASE_URL || "http://127.0.0.1:8000";

export const options = {
  stages: [
    { duration: "10s", target: 5 },
    { duration: "20s", target: 10 },
    { duration: "10s", target: 0 },
  ],
  thresholds: {
    checks: ["rate>0.99"],
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<750"],
  },
};

function sampleLead() {
  const names = [
    "Priya Sharma",
    "Rahul Verma",
    "Anil Kumar",
    "Meera Iyer",
    "Neha Singh",
  ];
  const name = names[(__VU + __ITER) % names.length];

  return [
    name,
    `k6.${__VU}.${__ITER}@example.com`,
    "+91 98765 43210",
    "Senior Software Engineer with 6 years of experience.",
    "Skills: Java, Spring Boot, AWS, Docker",
  ].join("\n");
}

export default function () {
  const payload = JSON.stringify({
    source: `k6:${__VU}:${__ITER}`,
    text: sampleLead(),
  });

  const res = http.post(`${BASE_URL}/api/v1/ingest/manual/json`, payload, {
    headers: { "Content-Type": "application/json" },
  });

  check(res, {
    "status is 200": (r) => r.status === 200,
    "lead has id": (r) => Boolean(r.json("id")),
    "lead routed": (r) => r.json("status") === "routed",
    "lead is HOT": (r) => r.json("tag") === "HOT",
  });

  sleep(1);
}
