import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_hosts_file(host):
    f = host.file('/etc/hosts')

    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


def test_graylog_server_package(host):
    pkg = host.package('graylog-server')

    assert pkg.is_installed


def test_graylogctl_binary(host):
    graylogctl = host.file('/usr/share/graylog-server/bin/graylogctl')

    assert graylogctl.exists
    assert graylogctl.mode & 0o111  # executable bit set


def test_server_conf(host):
    conf = host.file('/etc/graylog/server/server.conf')

    assert conf.exists
    assert conf.contains('password_secret')
    assert conf.contains('root_password_sha2')
