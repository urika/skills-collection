#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Quick email sender using configured QQ Mail account.
.DESCRIPTION
    Sends email to work email (wangjinsong@cebbank.com) by default,
    or to specified recipient. Uses pre-configured QQ Mail credentials.
.PARAMETER Subject
    Email subject (required)
.PARAMETER Body
    Email body content (default: empty)
.PARAMETER To
    Recipient email (default: wangjinsong@cebbank.com)
.PARAMETER Attachment
    File path(s) to attach
.EXAMPLE
    sendmail -Subject "测试"
.EXAMPLE
    sendmail -Subject "报告" -Body "请查收附件" -Attachment "C:\report.pdf"
.EXAMPLE
    sendmail -Subject "Hello" -To "other@example.com" -Body "Message"
#>

param(
    [Parameter(Mandatory=$true, Position=0)]
    [string]$Subject,
    
    [Parameter(Position=1)]
    [string]$Body = " ",
    
    [string]$To = "wangjinsong@cebbank.com",
    
    [Alias("a")]
    [string[]]$Attachment
)

$Sender = "29012498@qq.com"
$Password = "vwmswugjfexfcbch"
$Provider = "qq"

$ScriptPath = Join-Path $PSScriptRoot "send_email.py"

$ArgsList = @(
    "--from", $Sender,
    "--password", $Password,
    "--to", $To,
    "--subject", $Subject,
    "--body", $Body,
    "--provider", $Provider
)

if ($Attachment) {
    foreach ($file in $Attachment) {
        $ArgsList += "--attachment"
        $ArgsList += $file
    }
}

& python $ScriptPath @ArgsList
