from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch
from adapters import bot

class Bot(IsolatedAsyncioTestCase):
    async def test_acl(self):
        with patch.object(bot,'status') as call:
            self.assertIsNone(await bot.on_message('x','!qa',{'a'}))
            self.assertIsNone(await bot.on_message('a','!qa deploy',{'a'}))
            call.assert_not_called()
            call.return_value={'status':'FAILED','issues_count':1}
            self.assertIn('FAILED',await bot.on_message('a','!qa',{'a'}))
    def test_tool_name(self):
        with self.assertRaises(ValueError):
            bot.dispatch('execute',{})
    def test_args(self):
        with self.assertRaises(ValueError):
            bot.dispatch('beesky_check',{'cmd':'test'})
