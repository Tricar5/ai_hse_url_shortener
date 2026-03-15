import http from 'k6/http';
import {check, sleep} from 'k6';
import {Rate, Trend} from 'k6/metrics';


const BASE_URL = __ENV.BASE_URL || 'http://localhost:8000';
const TEST_USER = __ENV.TEST_USER || 'loadtest_user';
const TEST_PASSWORD = __ENV.TEST_PASSWORD || 'loadtest_password';

const withCacheTrend = new Trend('redirect_with_cache', true);
const noCacheTrend = new Trend('redirect_no_cache', true);
const errorRate = new Rate('errors');

export const options = {
    scenarios: {
        with_cache: {
            executor: 'ramping-vus',
            startVUs: 0,
            stages: [
                {duration: '30s', target: 20},
                {duration: '1m', target: 20},
                {duration: '30s', target: 0},
            ],
            exec: 'redirectWithCache',
            tags: {scenario: 'with_cache'},
        },
        no_cache: {
            executor: 'ramping-vus',
            startVUs: 0,
            stages: [
                {duration: '30s', target: 20},
                {duration: '1m', target: 20},
                {duration: '30s', target: 0},
            ],
            exec: 'redirectNoCache',
            startTime: '2m30s',
            tags: {scenario: 'no_cache'},
        },
    },

    thresholds: {
        redirect_with_cache: ['p(95)<200'],
        redirect_no_cache: ['p(95)<500'],
        errors: ['rate<0.1'],
    },
};

const JSON_HEADERS = {'Content-Type': 'application/json'};

function authHeaders(token) {
    return {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
    };
}

export function setup() {
    const regPayload = JSON.stringify({
        username: TEST_USER,
        password: TEST_PASSWORD,
    });

    http.post(`${BASE_URL}/auth/register`, regPayload, {
        headers: JSON_HEADERS,
    });

    const loginResp = http.post(
        `${BASE_URL}/auth/login`,
        regPayload,
        {headers: JSON_HEADERS},
    );

    const token = loginResp.status === 200
        ? loginResp.json('access_token')
        : null;

    const alias = `setup_${Date.now()}`;
    const resp = http.post(
        `${BASE_URL}/links/shorten`,
        JSON.stringify({url: 'https://example.com', alias: alias}),
        {headers: authHeaders(token)},
    );

    return {
        alias: resp.status === 201 ? alias : null,
    };
}

export function redirectWithCache(data) {
    if (!data.alias) return;

    const resp = http.get(`${BASE_URL}/links/${data.alias}`, {
        redirects: 0,
        headers: {'x-use-cache': 'true'},
    });

    withCacheTrend.add(resp.timings.duration);
    check(resp, {
        'cache: redirect 302': (r) => r.status === 302,
        'cache: has location': (r) => r.headers['Location'] === 'https://example.com',
    });
    errorRate.add(resp.status !== 302);

    sleep(0.1);
}

export function redirectNoCache(data) {
    if (!data.alias) return;

    const resp = http.get(`${BASE_URL}/links/${data.alias}`, {
        redirects: 0,
        headers: {'x-use-cache': 'false'},
    });

    noCacheTrend.add(resp.timings.duration);
    check(resp, {
        'no-cache: redirect 302': (r) => r.status === 302,
        'no-cache: has location': (r) => r.headers['Location'] === 'https://example.com',
    });
    errorRate.add(resp.status !== 302);

    sleep(0.1);
}
