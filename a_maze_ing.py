# ########################################################################### #
#   shebang: 0                                                                #
#                                                          :::      ::::::::  #
#   a_maze_ing.py                                        :+:      :+:    :+:  #
#                                                      +:+ +:+         +:+    #
#   By: fradiaz <fradiaz@student.42malaga.com>       +#+  +:+       +#+       #
#                                                  +#+#+#+#+#+   +#+          #
#   Created: 2026/11/24 21:48:03 by fradiaz             #+#    #+#            #
#   Updated: 2026/12/07 19:04:49 by fradiaz            ###   ########.fr      #
#                                                                             #
# ########################################################################### #

import sys
from typing import Any
from parser_argument import validate_input


def main() -> None:
    config_init = {dict[str, Any]}
    if len(sys.argv) == 2:
        try:
            config_init = validate_input(sys.argv[1])
        except Exception as error:
            print(error)
        else:
            print(config_init)
    else:
        print(
            "[Error] Enter the necessary parameters: \"config.txt\"",
            file=sys.stderr
            )


if __name__ == "__main__":
    main()
