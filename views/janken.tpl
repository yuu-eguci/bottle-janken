<!DOCTYPE html>
<html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <link rel="stylesheet" type="text/css" href="/static/janken.css" media="all">
        <link rel="icon" href="/static/00_rock.png">
        <title>BOTTLE SERVER</title>
    </head>

    <body>
        <div class="outer">
            <form action="/" method="post">

                <div class="inner_header" style="text-align:center;">
                    C'mon, J A N K E N...
                </div>

                <div class="inner_body">
                    <div class="shelf">
                        % if hand['mine'] != -1:
                        % name = hands[hand['mine']]
                        <img class="hand chosen" src="/static/0{{hand['mine']}}_{{name}}.png" alt="Computer: {{name}}">
                        % end
                    </div>
                    <div class="shelf">
                        % if result != -1:
                        % name = results[result]
                        % label = {'draw': 'DRAW', 'lost': 'YOU LOST..', 'won': 'YOU WON!!'}[name]
                        <span class="{{name}}">{{label}}</span>
                        % end
                    </div>
                    <div class="shelf">
                        <div class="box_row">
                            % for name, color in (('won', 'red'), ('draw', 'black'), ('lost', 'blue')):
                            <div class="button box_row_left" style="background:none;width:40px;">
                                <span role="img" aria-label="{{name}}" style="color:{{color}};">●</span>{{counter[name]}}
                                <input type="hidden" name="{{name}}" value="{{counter[name]}}">
                            </div>
                            % end
                        </div>
                        <a class="reset" href="/">reset</a>
                    </div>
                </div>

                <div class="inner_footer">
                    <div class="box_row">
                        % for i, name in enumerate(hands):
                        <div class="button box_row_left">
                            <button class="hand{{' chosen' if i == hand['his'] else ''}}" type="submit" name="his" value="{{i}}">
                                <img src="/static/0{{i}}_{{name}}.png" alt="{{name}}">
                            </button>
                        </div>
                        % end
                    </div>
                </div>

            </form>
        </div>
    </body>
</html>
