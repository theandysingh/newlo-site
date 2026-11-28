<?php
// Newlo enquiry handler. Every form on the site posts here and the enquiry is emailed to TO_ADDRESS.
// Change TO_ADDRESS if enquiries should go somewhere else.
const TO_ADDRESS   = 'hello@newlo.com.au';
const FROM_ADDRESS = 'website@newlo.com.au';

header('Content-Type: application/json');
header('X-Robots-Tag: noindex');
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); echo '{"ok":false}'; exit; }

// Spam traps: the hidden field must be empty and the form must not be sent within 3 seconds of loading
if (!empty($_POST['company_website'])) { echo '{"ok":true}'; exit; }
if (isset($_POST['_t']) && (int)$_POST['_t'] < 3) { echo '{"ok":true}'; exit; }

$clean = function ($v) { return trim(str_replace(["\r", "\n"], ' ', strip_tags((string)$v))); };
$email = filter_var($_POST['email'] ?? '', FILTER_VALIDATE_EMAIL) ?: '';
$form  = $clean($_POST['_form'] ?? 'Website enquiry');
$page  = $clean($_POST['_page'] ?? '');

$lines = [];
foreach ($_POST as $k => $v) {
    if (in_array($k, ['company_website', '_t', '_form', '_page'], true)) continue;
    if (is_array($v)) $v = implode(', ', $v);
    $v = trim(strip_tags((string)$v));
    if ($v === '') continue;
    $lines[] = ucwords(str_replace(['_', '-'], ' ', $k)) . ': ' . mb_substr($v, 0, 4000);
}
if (!$lines) { http_response_code(400); echo '{"ok":false}'; exit; }

$body = "New enquiry from newlo.com.au\n\nForm: $form\nPage: $page\n\n" . implode("\n", $lines) . "\n\nSent " . date('j M Y, g:ia') . "\n";
$subj = 'Newlo - ' . mb_substr($form, 0, 80);
$hdrs = 'From: Newlo Website <' . FROM_ADDRESS . ">\r\n";
if ($email) $hdrs .= 'Reply-To: ' . $email . "\r\n";
$hdrs .= "MIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\n";

$sent = @mail(TO_ADDRESS, '=?UTF-8?B?' . base64_encode($subj) . '?=', $body, $hdrs, '-f' . FROM_ADDRESS);
http_response_code($sent ? 200 : 500);
echo json_encode(['ok' => (bool)$sent]);
