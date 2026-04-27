#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Quick email receiver using configured QQ Mail account.
.DESCRIPTION
    Lists emails from QQ Mail inbox with various filtering options.
    Uses pre-configured QQ Mail credentials.
.PARAMETER Limit
    Maximum number of emails to fetch (default: 20)
.PARAMETER Unread
    Show only unread emails
.PARAMETER Today
    Show only today's emails
.PARAMETER From
    Filter by sender email address
.PARAMETER Subject
    Filter by subject keyword
.PARAMETER Folder
    Mailbox folder to check (default: inbox)
.EXAMPLE
    receivemail
.EXAMPLE
    receivemail -Unread -Today
.EXAMPLE
    receivemail -From "boss@company.com" -Limit 10
.EXAMPLE
    receivemail -Subject "Invoice" -Today
#>

param(
    [Alias("n")]
    [int]$Limit = 20,
    
    [Alias("u")]
    [switch]$Unread,
    
    [Alias("t")]
    [switch]$Today,
    
    [Alias("f")]
    [string]$From,
    
    [Alias("s")]
    [string]$Subject,
    
    [string]$Folder = "inbox"
)

$Email = "29012498@qq.com"
$Password = "vwmswugjfexfcbch"
$Provider = "qq"

$ScriptPath = Join-Path $PSScriptRoot "receive_email.py"

$ArgsList = @(
    "--email", $Email,
    "--password", $Password,
    "--provider", $Provider,
    "--folder", $Folder,
    "--limit", $Limit
)

if ($Unread) {
    $ArgsList += "--unread"
}

if ($Today) {
    $ArgsList += "--today"
}

if ($From) {
    $ArgsList += "--from"
    $ArgsList += $From
}

if ($Subject) {
    $ArgsList += "--subject"
    $ArgsList += $Subject
}

& python $ScriptPath @ArgsList
