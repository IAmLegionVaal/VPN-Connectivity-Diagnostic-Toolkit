# Synthetic DNS providers only; no network requests. Created by Dewald.
$ErrorActionPreference='Stop'
$global:EvidenceTestQueries=0
$global:EvidenceTestDeny=$false
function Resolve-DnsName {
    [CmdletBinding()]param($Name,$Server,$Type,[switch]$DnsOnly,[switch]$NoHostsFile,[switch]$QuickTimeout)
    $global:EvidenceTestQueries++
    if($global:EvidenceTestDeny){throw 'Synthetic provider unavailable'}
    $answer=if($Name -notlike 'www.*' -and $Server -eq '192.0.2.53'){'192.0.2.10'}else{'192.0.2.20'}
    [pscustomobject]@{Type=$Type;IPAddress=$answer}
}
$path=Join-Path (Split-Path $PSScriptRoot -Parent) 'Collect-SplitDnsEvidence.ps1'
$fixtureArgs=@{DomainName='example.invalid';InternalResolver='192.0.2.53';ExternalResolver='192.0.2.54'}
$failed=$false
try{ & $path @fixtureArgs }catch{$failed=$true}
if(!$failed -or $global:EvidenceTestQueries -ne 0){throw 'Probe must be opt-in'}
$result=(& $path @fixtureArgs -Probe)|ConvertFrom-Json
if($global:EvidenceTestQueries -ne 4 -or $result.records[0].apex_answers_equal -ne $false -or $result.records[0].www_answers_equal -ne $true){throw 'Wrong split DNS comparison'}
$global:EvidenceTestDeny=$true
$result=(& $path @fixtureArgs -Probe)|ConvertFrom-Json
if($result.records[0].apex_internal -ne 'unavailable' -or $null -ne $result.records[0].apex_answers_equal){throw 'Failure incorrectly treated as answer'}
Write-Output 'PASS: opt-in DNS queries, apex/www distinction and provider failure (mocked).'

